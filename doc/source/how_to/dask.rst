.. _dask:

########################################
 Chunk data and parallelize computation
########################################

*******
 TL;DR
*******

icclim make use of dask to chunk and parallelize computations. You can
configure dask to limit its memory footprint and CPU usage by
instantiating a distributed Cluster and by tuning dask.config options. A
configuration working well for small to medium dataset and simple
climate indices could be:

.. code:: python

   import dask
   from distributed import Client

   client = Client(memory_limit="10GB", n_workers=1, threads_per_worker=8)
   dask.config.set({"array.slicing.split_large_chunks": False})
   dask.config.set({"array.chunk-size": "100 MB"})
   icclim.index(in_files="data.nc", indice_name="SU", out_file="output.nc")

icclim preserves chunks already present on Dask-backed inputs when they are
reasonably large: the largest chunk must be at least one eighth of the
configured ``array.chunk-size`` (16 MiB with the default). Smaller chunks, such
as one chunk per daily file from ``open_mfdataset``, are rechunked
automatically because many tiny chunks make rolling windows, spells, bootstrap
and date-event computations much slower and heavier. Time chunks that are too
large (the largest chunk above eight times ``array.chunk-size``, 1 GiB with the
default, for example a single chunk along time) are kept, with a notice that advises
other chunks. Automatic chunking is also applied when an eager array is supplied. See :ref:`dask_chunk_policy` for the
details and the measurements.

Prepared percentile thresholds are an exception. They retain an internal
automatic rechunk after ``percentile_doy`` because preserving the generated
chunks produces missing-dependency Dask graphs on supported dependency
versions. This internal stabilization does not replace the source array's
chunks.

Chunk choices can substantially change graph size, wall time, and peak memory.
Benchmark representative inputs before selecting a production layout.

----

|  icclim uses xarray to manipulate data and xarray provides multiple
   backends to handle in-memory data.
|  By default, xarray uses numpy, this is overwritten in icclim to use
   dask whenever a path to a file is provided as input.
|  Numpy is fast and reliable for small dataset but may exhaust the
   memory on large dataset.
|  The other backend possibility of xarray is dask. dask can divide data
   into small chunk to minimize the memory footprint of computations.
   This chunking also enable parallel computation by running the
   calculation on each chunk concurrently.
|  This parallelization can speed up the computation but because each
   parallel thread will need multiple chunks to be in-memory at once, it
   can bring memory issues that chunking was meant to avoid.

|  In this document we first explain some concepts around dask,
   parallelization and performances, then we propose multiple dask
   configurations to be used with icclim.
|  You will also find a few dask pitfall dodging instructions which
   might help understanding why your computation doesn't run.
|  Each configuration aims to answer a specific scenario. For you own
   data, you will likely need to customize these configurations to your
   needs.

.. _dask_input_data:

*********************************************
 Practical advice on opening the input data
*********************************************

Open the data once
==================

Opening the files can cost more than the computation. When ``in_files`` is a list of
paths, icclim opens the list with ``xarray.open_mfdataset`` at every call, and
``icclim.indices`` makes one call per index, so it opens the list once per index. A
``Dataset`` (or a ``DataArray``) that you open yourself and pass as ``in_files`` is not
reopened by icclim for most indices, so you pay the opening once: open the data once and
reuse it. The bootstrap of some percentile indices (for example ``WSDI``, or a count
with a bounded percentile threshold) may read the files again behind a file-backed
Dataset.

.. code:: python

   import icclim
   import xarray as xr

   # Open the files once...
   ds = xr.open_mfdataset(["tasmax_day.nc", "tasmin_day.nc"])

   # ...then reuse the Dataset, for several indices at once
   result = icclim.indices(["SU", "TR", "DTR"], in_files=ds, slice_mode="year")

   # or for several calls
   summer_days = icclim.index(index_name="SU", in_files=ds, slice_mode="year")
   tropical_nights = icclim.index(index_name="TR", in_files=ds, slice_mode="year")

Measured on one machine (icclim 7.4.0, xarray 2026.2.0, the daily ``tasmax`` and
``tasmin`` of CNRM-CM6-1, one file per variable, both covering 1850-2014, 128 x 256 grid):
giving icclim the list of the two paths cost about 200 s in ``open_mfdataset`` at every
call, while building the index took about 4 s once the data was open, and the
computation about 15 s (``SU``, 30 years). ``icclim.indices`` with 5 indices and the
list of paths opened the list five times and took 1,065 s in total, 1,034 s of them
before the computation started. The same five indices on a Dataset opened once by the
user took 236 s in total, 202 s of them for the opening. In these tests the cost came
from merging files that hold different variables: 19 annual files of one variable
opened in under a second, two time-split files of one variable in about 0.4 s, while
two variables over two periods each (four files) took 85 s. Your layout may differ: time
the opening of your own files first.

Always give a base period to the percentile indices
===================================================

The percentile indices (for example ``TX90p``, ``WSDI`` or ``R95p``) need a base period.
Since icclim 7.5.0 (issue #697) they raise an error without it. Give it with
``base_period_time_range``, usually a 30-year period such as 1961-1990 (the ECA&D
convention):

.. code:: python

   result = icclim.index(
       index_name="TX90p",
       in_files=ds,
       var_name="tasmax",
       slice_mode="year",
       base_period_time_range=["1961-01-01", "1990-12-31"],
   )

The base period is explained in :ref:`thresholds_reference`. The generic functions (such
as ``icclim.count_occurrences``) do not take ``base_period_time_range``: the reference
period goes in the threshold, ``build_threshold("> 90 doy_per",
reference_period=[...])``, as shown in :ref:`generic_indices_recipes`.

Chunks when opening the files
=============================

Measured on the first layout above (one file per variable, 1850-2014, 128 x 256 grid):
opening the files with ``chunks={"time": 365}`` reduced the opening from about 200 s to
about 10 s, and gave the same results. This option alone was not tested on the other
layouts. In these tests, opening with ``chunks={"time": 365}`` did not reduce the peak
memory; the native chunks and ``"auto"`` do differ in memory, see
:ref:`dask_auto_versus_native` and :ref:`dask_bootstrap_memory`.

.. code:: python

   ds = xr.open_mfdataset(["tasmax_day.nc", "tasmin_day.nc"], chunks={"time": 365})

The choice of the chunks is a performance matter: test it on your own data (see also
:ref:`dask_chunk_policy`).

*********************
 The art of chunking
*********************

|  Dask proposes a way to divide large dataset into multiple smaller
   chunks that fit in memory.
|  This process is known as chunking and, with icclim there are 2 ways
   to control it.
|  First, you can open your dataset with xarray and do your own
   chunking:

.. code:: python

   import xarray
   import icclim

   ds = xarray.open_dataset("data.nc")
   ds = ds.chunk({"time": 10, "lat": 20, "lon": 20})

And then use ``ds`` dataset object as input for icclim.

.. code:: python

   icclim.index(in_files=ds, indice_name="SU", out_file="output.nc")

In that case, icclim will not re-chunk ``ds`` data. It is left to you to
find the proper chunking. For more information on how to properly chunk
see:

-  xarray guide:
   https://xarray.pydata.org/en/stable/user-guide/dask.html#chunking-and-performance
-  dask best practices:
   https://docs.dask.org/en/stable/array-best-practices.html

Another option is to leave dask find the best chunking for each
dimension. This is the recommended way and the default behavior of
icclim when using file a path in `in_files` parameter. In this case,
chunking can still be controlled by limiting the size of each individual
chunk:

.. code:: python

   import dask

   dask.config.set({"array.chunk-size": "50 MB"})
   icclim.su(in_files="data.nc")

By default, the dask chunk-size is around 100MB. You can also use
``with`` python keyword if you don't want this configuration to spread
globally. Internally, icclim will ask xarray and dask to chunk using
``"auto"`` configuration. This usually results in a pretty good
chunking. It chunks by respecting as much as possible how the data is
stored and will make chunks as large as approximately the configured
chunk-size. Moreover, some operations in icclim/xclim need to re-chunk
intermediary results. We usually try to keep the chunk sizes to their
initial value but re-chunking is costly and we sometimes prefer to
generate larger chunks to try improving performances. If you wish to
avoid this large chunking behavior, you can try the following dask
configuration:

.. code:: python

   dask.config.set({"array.slicing.split_large_chunks": True})

.. _dask_chunk_policy:

**************************************
 What icclim does with the chunks
**************************************

icclim looks at the largest chunk of a Dask-backed input, that is the product of
the largest chunk length of each dimension, times the size of one value. The limits
follow dask's ``array.chunk-size`` (128 MiB by default). The numbers below are for the
default and for daily ``float32`` data on a 128x256 grid, where one time step is
128 KiB.

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - Largest chunk
     - What icclim does
     - Example (30 years of daily data, 1.34 GiB in all)
   * - below 16 MiB (1/8 of ``array.chunk-size``)
     - rechunks all the dimensions with dask's ``"auto"``
     - one time step per chunk (``chunks={}`` on files that store one time step per
       chunk): rechunked to 11 chunks of 1024 days (717 for the last one), 128 MiB each
   * - 16 MiB to 1 GiB
     - keeps the chunks as they are, without notice
     - chunks of 365 or 366 days (46 MiB), chunks of 1024 days (128 MiB)
   * - above 1 GiB (8 times ``array.chunk-size``)
     - keeps the chunks as they are and prints a notice that advises other chunks
     - one chunk along time (1.34 GiB for 30 years, 7.4 GiB for 165 years)
   * - data in memory (numpy)
     - chunks it with ``"auto"``, as before
     - no notice

The limits scale with ``array.chunk-size``: setting it to ``"64 MiB"`` moves the limits
to 8 MiB and 512 MiB. The notice is printed on the standard output once per Python
process, whatever ``logs_verbosity``, and starts with "icclim: the input has one chunk, or
very long chunks, along time". It only advises: the data and its chunks are not modified,
and there is no parameter. To act on it, reopen the data with ``chunks="auto"`` or
``chunks={"time": 1024}``.

Time-contiguous chunks
======================

A chunk that holds the whole period along time is the worst layout. On CMIP6 data
(CNRM-CM6-1, 128x256 grid, daily, one file), the count, rolling and date indices needed
18 to 31 GiB and took about 1,700 to 1,820 s with one time chunk, against 13 to 51 s with
auto-sized chunks. The annual bootstrap percentile index (165 years) with one time chunk
was killed after 11 h 06 min at 27.7 GiB.

The cost follows the time extent of the chunked file, not the study period. Diagnosis
(count index, 30 years, full grid, one time chunk, CNRM-CM6-1 file of 60,265 time steps,
warm page cache; physical reads were not measured):

.. list-table::
   :header-rows: 1
   :widths: 46 18 16 20

   * - Input
     - Time
     - Peak memory
     - Logical read, tasks
   * - the whole file chunked in one time chunk, then the 30 years selected
     - 1,855 s
     - 18.1 GiB
     - 213 GB, 8,032 tasks
   * - the 30 years selected, then chunked in one time chunk
     - 342 s
     - 7.5 GiB
     - 38.7 GB, 3,039 tasks
   * - ``chunks="auto"``
     - 13.7 s
     - 1.95 GiB
     - not measured

The ratio of the logical reads (5.51) matches the ratio of the numbers of time steps
(5.50) and of the times (5.42): a time selection on one big chunk still reads the whole
chunk. This is also why the runs with one time chunk took about 1,700 s for 30, 60 and 165
years alike: the chunked file was the same. The profile shows the main thread waiting on a
lock while the tasks run; no cause is established for that wait.

icclim cannot undo this: it receives data that are already chunked, and a time selection
on one big chunk reads the whole chunk. The advice, in this order:

#. open the data with ``chunks="auto"`` or ``chunks={"time": 1024}``;
#. if one chunk is needed, select the period **before** chunking (``ds.sel(time=...)``
   on the unchunked data, then ``.chunk(...)``).

icclim does not rechunk such an input, because rechunking the time axis did not help.
Time and peak memory, measured with and without a rechunk of the time axis to chunks of
1024 days:

.. list-table::
   :header-rows: 1
   :widths: 36 32 32

   * - Index and period
     - with the rechunk
     - without the rechunk
   * - ``count``, 30 years
     - 1,769 s, 18.0 GiB
     - 1,697 s, 18.4 GiB
   * - rolling sum over 5 days, 30 years
     - 1,810 s, 18.0 GiB
     - not measured
   * - date index, 30 years
     - 1,698 s, 18.0 GiB
     - not measured
   * - bootstrap percentile index, 30 years
     - 1,692 s, 30.8 GiB
     - 1,760 s, 31.7 GiB
   * - ``count``, 165 years
     - 1,793 s, 30.7 GiB
     - 1,705 s, 31.4 GiB

The rechunk gave no gain in time or memory, and it changed the float32 sums, whose order
follows the chunks (rolling sum over 5 days: 40,607 of 983,040 values differed, by at
most 8.5e-4 in absolute value). The remedy is to open the data with other chunks, not to
rechunk afterwards: chunks defined as one huge chunk cannot be split into a stream of small
chunks once the data is opened.

.. _dask_auto_versus_native:

Auto versus native chunks
=========================

Opening the data with ``chunks="auto"`` and with ``chunks={}`` (the chunks stored in the
file, called native here) can give different timings and memory, even when icclim ends up
computing on nearly the same chunks.

Measurement (validation on CMIP6 data, master). The input is the daily ``tasmax`` of
CNRM-CM6-1, one file for 1850-2014 (60,265 time steps), 128x256 grid, ``float32``,
zlib-compressed and stored with one time step per chunk. It is not a set of yearly files.
One node, full grid:

- opened with ``chunks={}``: chunks of one time step, which icclim rechunks to chunks of
  1024 days;
- opened with ``chunks="auto"``: chunks of 1024 days;
- opened with ``chunks={"time": 1024}``: chunks of 1024 days.

The chunks that icclim computes on are identical for native and ``"auto"`` at 165 years
(59 time chunks), and differ by one chunk at 30 years (11 against 12). Yet the measured time
and memory differ:

.. list-table::
   :header-rows: 1
   :widths: 34 22 22 22

   * - Index and period
     - ``chunks="auto"``
     - ``chunks={"time": 1024}``
     - ``chunks={}`` (native)
   * - ``count``, 30 years
     - 11.4 s, 2.0 GiB
     - 12.5 s, 1.95 GiB
     - 22.4 s, 1.34 GiB
   * - ``count``, 165 years
     - 43.9 s, 3.9 GiB
     - 44.8 s, 3.79 GiB
     - 70.0 s, 1.65 GiB
   * - rolling sum over 5 days, 165 years
     - 47.1 s, 4.8 GiB
     - not measured
     - 74.3 s, 2.5 GiB
   * - date index, 165 years
     - 88.4 s, 5.9 GiB
     - not measured
     - 125.8 s, 4.7 GiB

Chunks of 1024 days given explicitly behave like ``"auto"``. The native chunks are slower
and use less memory, and their memory is almost flat with the length of the period, while
the memory of ``"auto"`` grows. Repeated runs vary: the native ``count`` took 19.1 s and
73.3 s in another run, and used 1.4 and 1.7 GiB.

This is a measurement under these conditions (one file, one time step per chunk). The
mechanism is not established. A likely reading is that rechunking many tiny chunks lets
dask stream them, while a chunk that is huge from the start cannot be split afterwards;
this has not been shown. Try ``"auto"`` and the native chunks on your own data, and pick
the one that needs less memory when RAM is the limit.

Synthetic example, not from the validation: with one file per year (30 files, 128x256
grid, native chunk of one time step), ``chunks={}`` gives 10957 chunks of one time step
that icclim rechunks to 1024 days (128 MiB), while xarray's ``chunks="auto"`` follows the
files and gives chunks of 365 or 366 days (46 MiB). With files stored in one contiguous
block per year, ``chunks={}`` and ``chunks="auto"`` give the same chunks (365 or 366
days).

RAM is the hard limit and time is the soft one: a computation that is too slow
finishes, a computation that needs more memory than the machine has is killed. If you
run out of memory, prefer the option that needs less memory, such as the native chunks in
the measurement above, or a smaller ``array.chunk-size``, even if it is slower.

.. _dask_bootstrap_memory:

Memory budget of the bootstrap
==============================

The percentile indices with a bootstrap over the years outside the base period tile the
grid so that the estimated memory of a tile stays within a budget,
``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``). It is a budget given to the
estimator, **not a cap** on the memory used by the process. Measured peak memory against
the 2 GiB budget: 13.4 GiB for a
study period of 30 years equal to the base period, about 6.7 times the budget; 1.05 to
1.5 times for 60 years; 1.2 to 2.2 times for 165 years. The 30-year case is not explained
yet and is being investigated: do not rely on the budget to bound the memory, and set
the Dask workers' memory limits to your machine.

The time of the bootstrap grows with the number of grid points and with the number of
years outside the base period. As measured, an annual ``TX90p`` on a full CMIP6 grid took
about 45 minutes for 60 years and 2.2 hours for 165 years, with auto-sized chunks. These
are measurements, not a rule.

*****************
 On performances
*****************

Computation of ECA&D indices can largely be done in parallel on spatial
dimensions. Indeed, the ECA&D indices available in icclim are all
computed on each individual pixel independently. In a ideal world it
means we could compute each pixel concurrently. In reality this would
result in considerable efforts necessary to chunk data that much, this
would be sub-optimal because the smaller chunk are, the greater dask
overhead is.

.. note::

   By overhead, we mean here the necessary python code running to move
   around and handle each independent chunk.

|  Another important aspect of dask to consider for performances is the
   generated task graph.
|  Dask creates a graph of all the actions (tasks) it must accomplish to
   compute the calculation.
|  This graph, created before the computation, shows for each chunk the
   route to follow in order to compute the climate index.
|  This allows some nice optimizations, for example if some spatial or
   time selections are done within icclim/xclim, it will only read and
   load in-memory the necessary data.
|  However, each task also adds some overhead and, most of the time a
   small graph will compute faster than a larger.

|  In this graph each chunk has it's own route of all the intermediary
   transformation it goes though. The more there are chunks the more
   routes are created.
|  In extreme cases, when there are a lot of chunks, the graph may take
   eons to create and the computation may never start.
|  This means that configuring a small chunk size leads to a potentially
   large graph.

|  The graph is also dependant of the actual calculation. A climate
   index like "SU" (count of days above 25°C) will obviously create a
   much simpler graph than WSDI (longest spell of at least 6 consecutive
   days where maximum daily
|  temperature is above the 90th daily percentile).
|  Finally the resampling may also play a role in the graph complexity.
   In icclim we control it with ``slice_mode`` parameter.
|  A yearly slice_mode sampling result in a simpler graph than a monthly
   sampling.

|  Beside, when starting dask on a limited system (e.g a laptop) it's
   quite easy to exhaust all available memory.
|  In that case, dask has multiple safety mechanism and can even kill
   the computing process (a.k.a the worker) once it reaches a memory
   limit (default is 95% of memory).
|  Even before this limit, the performances can deteriorate when dask
   measures a high memory use of a worker.
|  When a worker uses around 60% of its memory, dask will ask it to
   write to disk the intermediary results it has computed.
|  These i/o operations are much slower than in RAM manipulation, even
   on recent SSD disk.

Hence, there are multiple things to consider to maximize performances.

|  First, if your data (and the intermediary computation) fits in
   memory, it might be better to use Numpy backend directly.
|  To do so, simply provide the opened dataset to icclim:

.. code:: python

   ds = xarray.open_dataset("data.nc")
   icclim.index(in_files=ds, indice_name="SU", out_file="output.nc")

There will be no parallelization but, on small dataset it's unnecessary.
Numpy is natively really fast and dask overhead may slow it downs.

On the other hand when using dask we must:

-  Minimize the number of task to speed things up, thus divide data into
   **large enough chunks**.
-  Minimize the workload of each worker to avoid i/o operation, thus
   divide data into **small enough chunks**.

In the following we present a few possible configuration for dask.

*******************************************************
 Small to medium dataset (a few MB) - No configuration
*******************************************************

The first approach is to use default values. By default icclim relies on
dask's ``"auto"`` chunking and dask will be started with the threading
scheduler. This scheduler runs everything in the existing python process
and will spawn multiple threads to concurrently compute climate indices.
You can find more information on the default scheduler here:
https://docs.dask.org/en/stable/scheduling.html#local-threads

|  This can work on most cases for small to medium datasets and may
   yield the best performances.
|  However some percentile-based temperature indices (T_90p and T_10p
   families) may use a lot of memory even on medium datasets.
|  This memory footprint is caused by the bootstrapping of percentiles,
   an algorithm used to correct statistical biases.
|  This bootstrapping uses a Monte Carlo simulation, which inherently uses
   a lot of resources.
|  The longer the bootstrap period is, the more resources are necessary.
   The bootstrap period is the overlapping years between the period
   where percentile are computed (a.k.a "in base") and the period where
   the climate index is computed (a.k.a "out of base").
|  For dask-backed percentile count indices, icclim first tries a compiled
   bootstrap path that avoids building a very large Dask graph. When the case is
   outside that support boundary, icclim automatically falls back to bounded
   spatial tiles for an exact bootstrap computation.

.. note::

   -  To control the "in base" period, ``icclim.index`` provides the
      ``base_period_time_range`` parameter.
   -  To control the "out of base" period, ``icclim.index`` provides the
      ``time_range`` parameter.

For these percentile based indices, we recommend to use one of the
following configuration.

******************************************************
 Medium to large dataset (~200MB) - dask LocalCluster
******************************************************

By default, dask will run on a default threaded scheduler. This behavior
can be overwritten by creating you own "cluster" running locally on your
machine. This LocalCluster is distributed in a separate dask package
called "distributed" and is not a mandatory dependency of icclim.

To install it run:

.. code:: console

   $ conda install dask distributed -c conda-forge

See the documentation for more details:
http://distributed.dask.org/en/stable/

Once installed, you can delegate the ``LocalCluster`` instantiation
to the `distributed.Client` class. This ``Client`` object creates both a
``LocalCluster`` and a web application to investigate how your
computation is going. This web dashboard is very powerful and helps to
understand where are the computation bottlenecks as well as to visualize
how dask is working. By default it runs on ``localhost:8787``, you can
print the client object to see on which port it runs.

.. code:: python

   from distributed import Client

   client = Client()
   print(client)

By default dask creates a ``LocalCluster`` with 1 worker (process), CPU
count threads and a memory limit up to the system available memory.

.. note::

   -  You can see how dask counts CPU here:
      https://github.com/dask/dask/blob/main/dask/system.py
   -  How dask measures available memory here:
      https://github.com/dask/distributed/blob/main/distributed/worker.py#L4237
   -  Depending on your OS, these values are not exactly computed the
      same way.

The cluster can be configured directly through Client arguments.

.. code:: python

   client = Client(memory_limit="16GB", n_workers=1, threads_per_worker=8)

A few notes:

-  The CLient must be started in the same python interpreter as the
   computation. This is how dask know which scheduler to use.

-  If needed, the localCluster can be started independently and the
   Client connected to a running LocalCluster. See:
   http://distributed.dask.org/en/stable/client.html

-  Each worker is an independent python process and memory_limit is set
   for each of these processes. So, if you have 16GB of RAM don't set
   ``memory_limit='16GB'`` unless you run a single worker.

-  Memory sharing is much more efficient between threads than between
   processes (workers), see `dask doc
   <http://distributed.dask.org/en/stable/worker.html#thread-pool>`_

-  On a single worker, a good threads number should be a multiple of
   your CPU cores (usually \*2).

-  All threads of the same worker are idle whenever one of the thread is
   reading or writing on disk.

-  It's useless to spawn too many threads, there are hardware limits on
   how many of them can run concurrently and if they are too numerous,
   the OS will waste time orchestrating them.

-  A dask worker may write to disk some of its data even if the memory
   limit is not reached. This seems to be a normal behavior happening
   when dask knows some intermediary results will not be used soon.
   However, this can significantly slow down the computation due to i/o.

-  Percentiles based indices may need up to **nb_thread \* chunk_size \*
   30** memory which is unusually high for a dask application. We are
   trying to reduce this memory footprint but it means some costly
   re-chunking in the middle of computation have to be made.

Knowing all these, we can consider a few scenarios.

Low memory footprint
====================

Let's suppose you want to compute indices on your laptop while continue
to work on other subjects. You should configure your local cluster to
use not too many threads and processes and to limit the amount of memory
each process (worker) has available. On my 4 cores, 16GB of RAM laptop I
would consider:

.. code:: python

   client = Client(memory_limit="10GB", n_workers=1, threads_per_worker=4)

Eventually, to reduce the amount of i/o on disk we can also increase
dask memory thresholds:

.. code:: python

   dask.config.set({"distributed.worker.memory.target": "0.8"})
   dask.config.set({"distributed.worker.memory.spill": "0.9"})
   dask.config.set({"distributed.worker.memory.pause": "0.95"})
   dask.config.set({"distributed.worker.memory.terminate": "0.98"})

These thresholds are fractions of memory_limit used by dask to take a
decision.

-  At 80% of memory the worker will write to disk its unmanaged memory.
-  At 90%, the worker will write all its memory to disk.
-  At 95%, the worker pause computation to focus on writing to disk.
-  At 98%, the worker is killed to avoid reaching memory limit.

Increasing these thresholds is risky. The memory could be filled quicker
than expected resulting in a killed worker and thus loosing all work
done by this worker. If a single worker is running and it is killed, the
whole computation will be restarted (and will likely reach the same
memory limit).

High resources use
==================

If you want to have the result as quickly as possible it's a good idea
to give dask all possible resources. This may render your computer
"laggy" thought. On my 4 cores (8 CPU threads), 16GB of RAM laptop I
would consider:

.. code:: python

   client = Client(memory_limit="16GB", n_workers=1, threads_per_worker=8)

On this kind of configuration, it can be useful to add 1 or 2 workers in
case a lot of i/o is necessary. If there are multiple workers
``memory_limit`` should be reduced accordingly. It can also be necessary
to reduce chunk size. dask default value is around 100 MB per chunk
which on some complex indices may result in a large memory usage.

It's over 9000!
===============

This configuration may put your computer to its knees, use it at your
own risk. The idea is to bypass all memory safety implemented by dask.
This may yield very good performances because there will be no i/o on
disk by dask itself. However, when your OS run out of RAM, it will use
your disk swap which is sort of similar to dask spilling mechanism but
probably much slower. And if you run out of swap, your computer will
likely crash. To roll the dices use the following configuration
``memory_limit='0'`` in :

.. code:: python

   client = Client(memory_limit="0")

Dask will spawn a worker with multiple threads without any memory
limits.

***************************************
 Large to huge dataset (1GB and above)
***************************************

If you wish to compute climate indices of a large datasets, a personal
computer may not be appropriate. In that case you can deploy a real dask
cluster as opposed to the LocalCluster seen before. You can find more
information on how to deploy dask cluster here:
https://docs.dask.org/en/stable/scheduling.html#dask-distributed-cluster

However, if you must run your computation on limited resources, you can
try to:

-  Use only one or two threads on a single worker. This will drastically
   slow down the computation but very few chunks will be in memory at
   once letting you use quite large chunks.

-  Use small chunk size, but beware the smaller they are, the more dask
   creates tasks thus, the more complex the dask graph becomes.

-  Split your data into smaller netcdf inputs and run the computation
   multiple times.

The last point is the most frustrating option because chunking is
supposed to do exactly that. But, sometimes it can be easier to chunk
"by hand" than to find the exact configuration that fit for the input
dataset.

**************
 Real example
**************

On CMIP6 data, when computing the percentile based indices Tx90p for 20
years and, bootstrapping on 19 years we use:

.. code:: python

   client = Client(memory_limit="16GB", n_workers=1, threads_per_worker=2)
   dask.config.set({"array.slicing.split_large_chunks": False})
   dask.config.set({"array.chunk-size": "100 MB"})
   dask.config.set({"distributed.worker.memory.target": "0.8"})
   dask.config.set({"distributed.worker.memory.spill": "0.9"})
   dask.config.set({"distributed.worker.memory.pause": "0.95"})
   dask.config.set({"distributed.worker.memory.terminate": "0.98"})

****************************************
 Troubleshooting and dashboard analysis
****************************************

This section describe common warnings and errors that dask can raise.
There are also some silent issues that only dask dashboard can expose.
To start the dashboard, run the distributed ``Client(...)``. It should
be available on ``localhost:8787`` as a web application (type
"localhost:8787" in your browser address bar to access it).

Memory overload
===============

The warning may be ``"distributed.nanny - WARNING - Restarting worker"``
or the error ``"KilledWorker"``. This means the computation uses more
memory than what is available for the worker. Keep in mind that:

-  ``memory_limit`` parameter is a limit set for each individual worker.

-  Some indices, such as percentile based indices (R__p, R__pTOT, T_90p,
   T_10p families) may use large amount of memory. This is especially
   true on temperature based indices where percentiles are bootstrapped.

-  You can reduce memory footprint by using smaller chunks.

-  Each thread may load multiple chunks in memory at once.

|  To solve this issue, you must either increase available memory per
   worker or reduce the quantity of memory used by the computation.
|  You can increase memory_limit up to your physical memory available
   (RAM) with ``Client(memory_limit="16GB")``.
|  This increase can also speed up computation by reducing writes and
   reads on disk.
|  You can reduce the number of concurrently running threads (and
   workers) in the distributed Client configuration with
|  ``Client(n_workers=1, threads_per_worker=1)``. This may slow down
   computation.
|  You can reduce the size of each chunk with
   ``dask.config.set({"array.chunk-size": "50 MB"})``, default is around
   100MB.
|  This may slow down computation as well.
|  Or you can combine the three solutions above.
|  You can read more on this issue here:
   http://distributed.dask.org/en/stable/killed.html

Garbage collection "wasting" CPU time
=====================================

|  The warning would be: ``distributed.utils_perf - WARNING - full
   garbage collections took xx% CPU time recently (threshold: 10%)``
|  This is usually accompanied by: ``distributed.worker - WARNING -
   gc.collect() took 1.259s. This is usually a sign that some tasks
   handle too many Python objects at the same time. Rechunking the work
   into smaller tasks might help.``
|  Python runs on a virtual machine (VM) which handles the memory
   allocations for us.
|  This means the VM sometimes needs to cleanup garbage objects that
   aren't referenced anymore.
|  This operation takes some CPU resource but free the RAM for other
   uses.
|  In our dask context, the warning may be raised when icclim/xclim has
   created large chunks which takes longer to be garbage collected.
|  This warning means some CPU is wasted but the computation is still
   running. It might help to re-chunk into smaller chunk.

Internal re-chunking
====================

|  The warning would be: ``PerformanceWarning: Increasing number of
   chunks by factor of xx``.
|  This warning is usually raised when computing percentiles.
|  In percentiles calculation step, the intermediary data generated to
   compute percentiles is much larger than the initial data.
|  First, because of the rolling window used to retrieve all values of
   each day, the analysed data is multiplied by window size (usually by
   5).
|  Then, for temperature indices such as Tx90p, we compute percentiles
   for each day of year (doy).
|  This means we must read almost all chunks of time dimension.
|  To avoid consuming all RAM at once with these, icclim/xclim
   internally re-chunk data that's why dask warns that many chunks are
   being created.
|  In that case this warning can be ignored.

Computation never starts
========================

|  The error raised can be ``CancelledError``.
|  We can also acknowledge this by looking at dask dashboard and not
   seeing any task being schedule.
|  This usually means dask graph is too big and the scheduler has
   trouble creating it.
|  If your memory allows it, you can try to increase the chunk-size with
   ``dask.config.set({"array.chunk-size": "200 MB"})``.
|  This will reduce the amount of task created on dask graph.
|  To compensate, you may need to reduce the number of running threads
   with ``Client(n_workers=1, threads_per_worker=2)``.
|  This should help limit the memory footprint of the computation.

.. note::

   Beware, if the computation is fast or if the client is not started in
   the same python process as icclim, the dashboard may also look empty
   but the computation is actually running.

Disk read and write analysis - Dashboard
========================================

|  When poorly configured, the computation can spend most of its CPU
   time reading and writing chunks on disk.
|  You can visualize this case by opening dask dashboard, usually on
   ``localhost:8787``.
|  In the status page, you can see in the right panel each task
   dynamically being added.
|  In these the colourful boxes, each color represent a specific task.
|  I/O on disk is displayed as orange transparent boxes. You should also
   see all other threads of the same worker stopping when one thread is
   reading or writing on disk.
|  If there is a lot of i/o you may need to reconfigure dask.
|  The solution to this are similar to the memory overload described
   above:

   -  You can increase total available memory with
      ``Client(memory_limit="16GB")``.

   -  You can decrease memory pressure by reducing chunk size with
      ``dask.config.set({"array.chunk-size": "50 MB"})`` or by reducing
      number of threads with ``Client(n_workers=1,
      threads_per_worker=2)``.

|  Beside, you can also benefit from using multiple worker in this case.
|  Each worker is a separate non blocking process thus they are not
   locking each other when one of them need to write or read on disk.
   They are however slower than threads to share memory, this can result
   in the "chatterbox" issue presented below.

.. note::

   -  Don't instantiate multiple client with different configurations,
      put everything in the same Client constructor call.
   -  Beware that percentile bootstrap can still produce **a lot** of i/o on
      large overlapping reference and study periods.
   -  This bootstrap is scientifically important when percentile thresholds are
      computed on a reference period that overlaps the study period, especially
      for ETCCDI-style percentile-based extreme indices such as the 10th and
      90th percentile temperature indices. For dask-backed percentile count
      indices, icclim first tries a compiled path and otherwise falls back to an
      exact tiled path, so users do not need to manage a huge bootstrap graph
      themselves. If the exact overlap treatment is still operationally
      impossible, a user may explicitly choose ``bootstrap=False`` only for fast
      exploratory assessment. This disables the overlap correction, so
      percentile-based results can be scientifically biased and should not be
      treated as the corrected final result.
   -  Expert configuration: lower
      ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``) to reduce peak
      memory further, for example ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY=512MB``.
      This creates more spatial tiles and can be slower, but each tile asks dask
      to keep less bootstrap working data in memory.
   -  Expert diagnostics: ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` overrides the
      memory-derived tile size with an explicit maximum number of spatial cells
      per tile. ``ICCLIM_BOOTSTRAP_MODE=safe`` forces the exact tiled path.
      ``ICCLIM_BOOTSTRAP_MODE=default`` keeps the older reference bootstrap
      graph path for diagnostics and comparison only.

Worker chatterbox syndrome - Dashboard
======================================

|  In all this document, we mainly recommend to use a single worker with
   multiple threads.
|  Most of the code icclim runs is relying on dask and numpy, and both
   release the python GLI (More details on GIL here:
   https://realpython.com/python-gil/).
|  This means we can benefit from multi threading and that's why we
   usually recommend to use a single process (worker) with multiple
   threads.
|  However, some configuration can benefit from spawning multiple
   processes (workers).
|  In dask dashboard, you will see red transparent boxes representing
   the workers communicating between each other.
|  If you see a lot of these and if they do not overlap much with other
   tasks, it means the workers are spending most of their CPU times
   exchanging data.
|  This can be caused by either:

   -  Too many workers are spawned for the amount of work.
   -  The load balancer has a lot of work to do.

|  In the first case, the solution is simply to reduce the number of
   workers and eventually to increase the number of threads per worker.
|  For the second case, when a worker has been given too many task to
   do, the load balancer is charged of redistributing these task to
   other worker. It can happen when some task take significant time to
   be processed.
|  In icclim/xclim this is for example the case of the ``cal_perc``
   function used to compute percentiles.
|  There is no easy solution for this case, letting the load balancer do
   its job seems necessary.

Idle threads
============

|  When looking at dask dashboard, the task timelines should be full of
   colors.
|  If you see a lot of emptiness between colored boxes, it means the
   threads are not doing anything.
|  It could be caused by a blocking operation in progress (e.g i/o on
   disk). Read `Disk read and write analysis - Dashboard`_ above in that
   case.
|  It could also be because you have set too many threads and the work
   cannot be properly divided between each thread.
|  In that case, you can simply reduce the number of thread in Client
   configuration with ``Client(n_workers=1, threads_per_worker=4)``.

.. _dask_write_lock:

*****************************************************
 Writing a netCDF result from a threaded computation
*****************************************************

With xarray before 2026.12.0, writing a netCDF result computed by dask
with the default threaded scheduler can hang (xarray issue GH11622). The
reading and the writing threads can take the netCDF-C and HDF5 locks in
opposite orders, so every thread ends up waiting. The computation then
stays frozen without any error message. It happens when the input is
read from netCDF4 files and the result is written with ``to_netcdf``.

What icclim does for its own write
==================================

When ``out_file`` is given, icclim writes the result itself. If the
installed xarray is older than 2026.12.0, the result is dask-backed and
you have not chosen a dask scheduler, icclim runs that write with
``dask.config.set(scheduler="synchronous")`` and restores the dask
configuration afterwards. An INFO log line tells when this happens. The
computed values are not affected. icclim considers that you chose a
scheduler when a scheduler or a pool is set in the dask configuration, or
when a ``distributed`` client is active: in those cases icclim does not
change anything.

If you write the result yourself
================================

icclim does not change the write you do yourself with ``to_netcdf``. With
xarray before 2026.12.0, use one of these workarounds:

.. code:: python

   import dask

   result = icclim.index(in_files="data.nc", index_name="SU")

   # 1. write with the synchronous scheduler
   with dask.config.set(scheduler="synchronous"):
       result.to_netcdf("output.nc")

   # 2. or compute the result before writing it
   result.compute().to_netcdf("output.nc")

xarray 2026.12.0 or newer fixes the problem. It requires Python 3.12 or
newer, so there is no fixed xarray for Python 3.11.

************
 Conclusion
************

|  We can't provide a single configuration which fits all possible
   datasets and climate indices.
|  In this document we tried to summarize the few configurations we
   found useful while developing icclim.
|  You still need to tailor these configurations to your own needs.

.. note::

   -  This document has been rewritten in january 2022 and the whole
      stack under icclim is evolving rapidly.
   -  Some information presented here might become outdated quickly.
