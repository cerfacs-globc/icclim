#################
 Release history
#################

**********
Unreleased
**********

-  [Fix] Compiled bootstrap ``deficit`` applies ``threshold_min_value``
   to mask days below the floor (PR #764).

   -  Before: on the compiled bootstrap path, days below ``threshold_min_value``
      stayed in ``mean_threshold - study``, so ``deficit`` with a floor was too large
      (the reference and exact paths masked them).
   -  Measured (7.5.1): on the regression test case (183 wet days at 5 mm/day, 182 dry days,
      threshold 10 mm/day, ``threshold_min_value="1 mm/day"``), the compiled path
      gave 2735 against 915 on the reference path.
   -  Now: the compiled path masks days below the floor before adding daily
      deficits, matching the reference and exact paths.

-  [Fix] The output file that icclim writes with ``out_file`` no longer hangs with xarray
   before 2026.12.0 (xarray issue GH11622). In those releases ``CombinedLock`` removes
   duplicate locks with ``tuple(set(locks))``, so a reader and a writer can take the netCDF-C
   and HDF5 locks in opposite orders (read in the xarray sources for every release from
   2024.11.0, the oldest xarray supported by icclim, to 2026.9.0). xarray 2026.12.0 sorts the
   locks and requires Python 3.12 or newer, so Python 3.11 has no fixed xarray. First affected
   version: not measured.

   -  Measured on Kraken (2026-12-10 to 2026-12-12), writing a dask-backed result with
      ``to_netcdf`` from a netCDF4-backed input with the default threaded scheduler: 12 stalls
      in 58 runs on the harness call, 1 stall in 20 runs of icclim's own ``out_file`` path, and
      2 stalls in 10 runs of the ``provenance_out`` real-data case on master (36 threads waiting
      in ``xarray/backends/locks.py``, frozen at about 1.7 GB read). The synchronous scheduler
      stalled 0 times in all workloads, with identical outputs. Median time ratio
      synchronous/default: 1.03 (reading-bound, dataset input), 1.21 (reading-bound, path-string
      input), 1.03 (CPU-bound TX90p).
   -  Now: with xarray before 2026.12.0, icclim runs its own write with dask's synchronous
      scheduler, only when the result is dask-backed and no dask scheduler or distributed
      client was chosen by the user. The dask configuration is restored after the write and one
      INFO line is logged. Users who write the result themselves are not affected: see the
      workarounds in the dask how-to page.

-  [Behaviour change] Sub-daily input (a time step finer than one day, such as hourly or
   3-hourly data) to the indices that use temperature variables (``tas``, ``tasmax``,
   ``tasmin``) is now aggregated to daily values by default, for the ECA&D and DCSC
   indices and for the generic indices (issue #407). First affected version: not
   measured.

   -  Before: the indices counted or averaged the time steps. For example SU on hourly
      data counted hours, and a generic ``count_occurrences`` returned hours (or
      3-hour steps) instead of days. Now the data are reduced to one value per UTC calendar
      day first (``tasmax``: maximum of the steps, ``tasmin``: minimum, ``tas``: mean of
      the steps), so the index gives the same result as for daily input, in days.
      Sub-daily ``tasmax`` and ``tasmin`` values are interpreted as the maximum and the
      minimum within each time step. The mean of the steps differs from the ECA&D ATBD,
      which builds the daily mean temperature as ``(TX + TN) / 2``.
   -  One warning per call names the time step, the aggregation and the arguments that
      change it. The aggregation is recorded in the ``history`` attribute and in the
      provenance.
   -  To keep the time steps (the previous behaviour), pass the new keyword-only argument
      ``aggregation_frequency="timestep"``. For a standard index it still raises for
      the indices that are guarded against sub-daily input. A generic index also accepts
      a fixed target frequency such as ``"6h"`` and the new ``aggregation_method``
      (``"max"``, ``"min"``, ``"mean"``, ``"sum"``), which is required to aggregate a
      variable that has no standard aggregation.
   -  A day with a missing time step is missing by default. The new keyword-only
      ``aggregation_min_valid_fraction`` (default 1) sets the minimum fraction of valid steps
      of a day. Percentile thresholds and base periods are computed from the daily
      values, per day of year.
   -  A generic index on a variable that is not a temperature variable (precipitation,
      wind, sunshine, humidity...) is not changed yet: it keeps computing on the time
      steps unless ``aggregation_method`` is given. Their standard aggregation comes
      later.
   -  The 16 indices that use the temperature variables only and were guarded against
      sub-daily input (TG90p, TN90p, TX90p, TG10p, TN10p, TX10p, WSDI, CSDI, HI, BEDD,
      vDTR, GSL and the DCSC TX10, TX90, TN10 and TN90) are no longer guarded, see
      :ref:`sub_daily_input`. The 16 indices that use precipitation still raise the
      error. Daily input is unchanged.

-  [Behaviour change] Sub-daily input to the indices that are defined on daily values now
   raises an ``InvalidIcclimArgumentError`` instead of silently returning step-based
   numbers (issue #407). First affected version: not measured.

   -  The error names the index and the detected time step, and asks to aggregate the data
      to daily first (for example with ``da.resample(time="1D").mean()``, ``.max()``,
      ``.min()`` or ``.sum()``, as appropriate for the variable). It is a temporary guard:
      each index will later adapt to the source frequency.
   -  Measured on a daily series repeated 8 times as 3-hourly, these indices gave different
      numbers from the daily input: TG90p, TN90p, TX90p, TG10p, TN10p, TX10p, WSDI, CSDI,
      CD, CW, WD, WW, RX5day, PRCPTOT, HI, BEDD, vDTR, R75p, R95p, R99p, R75pTOT, R95pTOT,
      R99pTOT, the DCSC TX10, TX90, TN10, TN90, PQ90, PQ99, R99 and PFL90, and GSL failed
      with "More than 1 instance of date ...". 32 indices are guarded in all.
   -  The percentile of a raw sub-daily series is computed over the steps, not over the
      daily values (the wet-day minimum of 1 mm/day is also applied to the steps), so the
      thresholds of R75p, R95p, R99p, PQ90, PQ99 and the other precipitation percentile
      indices differ from the daily ones.
   -  Daily input is unchanged for every ECA&D and DCSC index (values identical to the
      previous version), and so is sub-daily input to the other indices.

-  [Fix] Sub-daily input on a cftime time axis (the ``noleap``, ``360_day``, ``all_leap``
   and ``julian`` calendars, or the standard calendar read with ``use_cftime=True``) no
   longer fails with ``ValueError: [icclim] Unable to infer frequency`` (issue #407).
   First affected version: not measured.

   -  Before: the sampling frequency of the input was inferred with pandas, which cannot
      build a date range from a cftime start, so every index failed on 1h, 3h, 6h and
      12h cftime input. Daily cftime input and sub-daily input with a pandas time axis
      were not affected. A series whose time steps are not regular (for example repeated
      time steps) still raises the same error.

-  [Fix] ``out_unit="%"`` on ``count_occurrences`` (and the indices built on it) now divides
   the count by the number of time steps the period contains in the calendar and at the
   source frequency of the data (issues #351 and #407). First affected version: not measured.

   -  Before: a custom season (``slice_mode=["season", [1, 2, 3]]``) was divided by the
      length of a year (``[1, 2, 3]`` gave 4.92 where 19.78 is right), the DJF season that
      starts the year before a leap year was divided by 91 instead of 90, and hourly or
      sub-daily data were divided by a number of days (391.8 for 1434 hours of a year, 16.3
      is right).
   -  The denominator is nominal, as before: an incomplete period at the edge of the data is
      still divided by the steps of the full period, and still gives NaN unless
      ``allow_missing_periods=True``. The values that were already right (year, month
      and the fixed seasons of daily data in the standard and noleap calendars) are unchanged.

-  [Behaviour change] The percentile bootstrap with ``only_leap_years=True`` gives
   different counts for the years of the base period (they were wrong, and zero for some
   of them), and the compiled path handles it (issue #755). This also fixes the counts of
   the issue: the years of the base period that are not leap years were counted as 0.
   The counts of the years of the base period change a lot (see below); the years
   outside of the base period are unchanged.

   -  Before: the bounds of the base period of a percentile threshold were built from
      the leap years only, so with ``base_period_time_range=("1990-01-01",
      "1999-12-31")`` they were 1992-01-01 to 1996-12-31. Every path (compiled,
      reference and exact) then used all the years inside these bounds as the sample
      of the replicates, including the years that are not leap years, whereas the
      percentiles were computed from the leap years. The years of the base period
      after the last leap year were not bootstrapped, and the others were replaced by
      replicates of years that are not in the sample of the percentile. The compiled
      path was switched off for ``only_leap_years`` (it ran the exact path).
   -  Measured on synthetic data (one value per year, 100 degC except 1992=10, 1996=20,
      2000=30, 2004=40 and 2008=50, ``> 90 doy_per`` and a window of 1 day, study
      period and base period 1990-1999, yearly count): 365, 365, 0, 0, 0, 0, 0, 365, 365,
      365 before, 365, 365, 0, 365, 365, 365, 366, 365, 365, 365 now (the expected
      values of an independent calculation: each leap year replaced by the other leap
      years, the other years using the nominal thresholds). On random daily data (seasonal
      cycle, float32, window of 5 days, 2 years before the base period and 3 after,
      yearly count, 90th percentile), the counts of the years of the base period change
      for all the leap years (by up to 13.2 days for a base of 1990-1999 with 2 leap
      years, 5.3 days with 5 leap years, 6.1 days with 8 leap years) and for 38 %, 80 %
      and 88 % of the other years of the base period (by up to 8.5, 4.6 and 7.6 days);
      the years outside of the base period are identical. The counts of the years of
      the base period that were wrong or zero before are therefore expected to change
      by several days, not by rounding.
   -  Now: the bounds of the base period are not narrowed to the leap years, and the
      sample of the percentiles and of the replicates is the set of the leap years of
      the base period (``PercentileThreshold.bootstrap_sample_years``). Each leap year
      of the base period is replaced by each of the other leap years. The years of the
      base period that are not in the sample are handled like the years outside of the
      base period: nominal thresholds and no replicate. With a single leap year in the
      base period there is no replicate and the counts use the nominal thresholds. A
      base period without any leap year is an error ("No leap year in current dataset")
      on all the paths, as before. The compiled path handles ``only_leap_years``: it
      builds its sample from the leap years, and the compiled, reference and exact paths
      agree (relative difference below 1e-12 on the averages, which are summed in
      another order; the reference and exact paths are identical).

-  [Doc] The page "What is a climate index" describes the indices as they are computed
   and lists the 66 indices of the registry.

-  [Behaviour change] The reference and the exact percentile bootstrap paths compute the
   percentiles of the replicates with the circular window of icclim, as the compiled
   path does (issue #756, first part). The compiled path is unchanged.

   -  Before: icclim computes the nominal percentile of the days of the year, and the
      percentiles of the compiled and of the eager bootstrap, with a window that wraps
      around the year boundaries (the window of the first days of the first year
      includes the last days of the last year of the base period). The reference path
      (``ICCLIM_BOOTSTRAP_MODE=default``) and the exact path (``safe``) used xclim's
      bootstrap, which computes the percentiles of the replicates with a window that is
      truncated at the ends of the base period. The thresholds of the first and of the
      last ``doy_window_width // 2`` days of the year of the replicates (the first and
      the last 2 days with the default window of 5 days) therefore differed between the
      paths, and so did the counts of the in-base years of the compiled path and of the
      other two (the years outside of the base period were not affected, and a window of
      1 day neither).
   -  Measured on synthetic data (random daily float32 series with a seasonal cycle, a
      3 x 3 grid of points, base period starting in 1961, study period 10 years longer
      than the base period, 90th percentile, yearly count, master before this change
      against this change): the thresholds of the replicates change on the first and on
      the last ``doy_window_width // 2`` days of the year only (the other days change by
      less than 1e-3 K, the rounding of float32 data). With a window of 5 days they
      change by up to 0.30 K (5 base years), 0.18 K (10 base years) and 0.13 K (30 base
      years), by 0.08 K, 0.04 K and 0.01 K on average over those days; with a window of
      15 days and 10 base years by up to 0.30 K (0.07 K on average over those days). The
      counts of the in-base years of the reference path change for 4.4 % (5 base years),
      6.7 % (10 base years) and 1.5 % (30 base years) of the values with a window of 5
      days, and for 12.2 % (10 base years) with a window of 15 days, by 0.56 day at most;
      the counts of the years outside of the base period are identical. Before, the
      counts of the reference path and of the compiled path differed by up to 0.56 day on
      the in-base years; now they agree to 1e-14. The counts of the compiled path do not
      change.
   -  Measured on real data (Kraken, exclusive node, 8 threads, CNRM-CM6-1 quarter
      grid of 8,192 grid points, ``TX90p``, base period 1961-1990, study period
      1961-2014, window of 5 days unless stated, master at ``706a88ba`` against this
      change):

      -  compiled path: bit for bit identical on master and on this change for yearly
         slices (windows of 5 and of 1 day) and monthly slices (0 differing values);
      -  reference and exact paths against the compiled path, in-base years, before:
         4,936 of 245,760 values (2.0 %) of the yearly slices differ by more than
         5e-5 day, by 1.38 day at most; 4,950 values of the monthly slices, by 1.38 day
         at most. After: no value differs by more than 5e-5 day (1.7e-13 day at most)
         for the yearly slices with windows of 5 and of 1 day and for the monthly
         slices;
      -  the years outside of the base period are unchanged on all paths;
      -  time and peak memory of the exact path (``ICCLIM_BOOTSTRAP_MODE=safe``),
         master against this change: yearly, window of 5 days, 3,479 s and 2.06 GiB
         against 3,964 s and 2.15 GiB (+14 % time); monthly, window of 5 days, 4,026 s
         and 2.15 GiB against 4,496 s and 2.23 GiB (+12 %); yearly, window of 1 day,
         3,093 s and 1.90 GiB against 3,422 s and 2.11 GiB (+11 %). Reference path,
         yearly, window of 5 days: 1,001 s and 12.9 GiB against 1,168 s and 15.2 GiB
         (+17 % time, +18 % memory). Compiled path, yearly, window of 5 days: 424 s
         against 419 s.

   -  Now: the reference and the exact paths use a copy of xclim's ``percentile_bootstrap``
      and ``bootstrap_func`` in which the percentiles of the replicates are computed
      with the circular window of icclim (a copy rather than a change of xclim, which
      does not allow to choose the percentile function and is shared with the other
      users of xclim in the process). The compiled, reference, exact and eager paths
      therefore use the same window for the nominal percentile and for the replicates;
      the counts of the compiled path and of the reference path agree to 1e-12
      (relative) and those of the reference path and of the exact path are identical.
      The in-base values of the reference and of the exact paths change as described
      above. The compiled kernels are not touched. The percentiles of the replicates
      are evaluated block by block, as xclim does, so that the task graph has the size of
      xclim's (a first version that called the circular window directly on the dask
      arrays built a graph 17 times larger and was about 4 times slower, with far more
      memory at scale). The seasonal slice modes are not changed by this entry.

-  [perf] The compiled percentile bootstrap (``TX90p`` and the other percentile count
   indices) is 5 to 7 times faster on a full CMIP6 grid, with identical values.

   -  Before: for each in-base year, each of the n-1 replicates recomputed a full
      percentile series (the percentile of every day of the year, selected from n x w
      values), and the loop over (year, cell) gave the threads contiguous blocks of
      years, so with a study longer than the base period the threads that received only
      the cheap out-of-base years stayed idle. The time grew as n\ :sup:`2.6` on
      synthetic data, nearly all of it in the percentiles (0.15 to 0.4 % in the
      counting of exceedances). ``TX90p`` yearly on CNRM-CM6-1 ``tasmax`` (base period
      1961-1990, study period 1961-2014, ``doy_window_width=5``, full grid, 8 threads)
      took 10,085 s.
   -  Measured on real data (CNRM-CM6-1 ``tasmax``, ``TX90p``, base period 1961-1990,
      study period 1961-2014, full grid, 8 threads, Kraken, exclusive node; master at
      ``baddbefa`` against this change):

      -  yearly, ``doy_window_width=5``: 10,085 s to 1,589 s (6.35x);
      -  monthly, ``doy_window_width=5``: 11,154 s to 1,617 s (6.90x);
      -  yearly, ``doy_window_width=1``: 2,986 s to 560 s (5.33x);
      -  the values are bit for bit identical (0 differing values in the three cases);
      -  the peak memory is similar (1.84 to 1.93 GiB).

   -  Measured on synthetic data (random daily float32 series with a seasonal cycle, an
      8 x 8 grid, study period 10 years longer than the base period, 4 core machine,
      ``TX90p``-style yearly count, time of the compiled kernel, old / new):

      .. list-table::
         :header-rows: 1

         * - base years
           - window
           - 1 thread (old / new)
           - 4 threads (old / new)
           - speed-up (1 / 4 threads)
         * - 5
           - 1
           - 0.09 / 0.08 s
           - 0.07 / 0.05 s
           - 1.1x / 1.3x
         * - 5
           - 5
           - 0.39 / 0.48 s
           - 0.22 / 0.15 s
           - 0.8x / 1.5x
         * - 5
           - 15
           - 1.09 / 1.17 s
           - 0.60 / 0.31 s
           - 0.9x / 1.9x
         * - 10
           - 1
           - 0.64 / 0.38 s
           - 0.25 / 0.19 s
           - 1.7x / 1.3x
         * - 10
           - 5
           - 2.50 / 1.79 s
           - 1.37 / 0.48 s
           - 1.4x / 2.8x
         * - 10
           - 15
           - 6.85 / 4.47 s
           - 3.19 / 1.33 s
           - 1.5x / 2.4x
         * - 20
           - 1
           - 4.42 / 2.01 s
           - 2.18 / 0.57 s
           - 2.2x / 3.8x
         * - 20
           - 5
           - 18.55 / 6.91 s
           - 6.89 / 2.00 s
           - 2.7x / 3.4x
         * - 20
           - 15
           - 50.00 / 18.87 s
           - 18.72 / 4.94 s
           - 2.6x / 3.8x
         * - 30
           - 1
           - 16.42 / 4.07 s
           - 5.57 / 1.19 s
           - 4.0x / 4.7x
         * - 30
           - 5
           - 63.32 / 16.03 s
           - 21.19 / 4.35 s
           - 4.0x / 4.9x
         * - 30
           - 15
           - 171.43 / 42.48 s
           - 56.86 / 11.17 s
           - 4.0x / 5.1x

      The 4 thread figures include the new loop order. Below 8 base years the old
      percentile is kept (no gain), so the first rows differ only by the loop order and
      the noise of the measurement.
   -  Now: the sample of each day is sorted once per target year and cell. Each
      replicate removes the values of the replaced year, inserts those of the
      substitute year and finds the two ranks of the percentile by binary search, with
      the same interpolation, handling of missing values and rounding as before. The
      (year, cell) loops run cell by cell, so that each thread gets in-base and
      out-of-base years alike. The values are bit for bit identical to the previous
      kernel (checked on float32 and float64, windows 1 to 15, bases of 2 to 30 years,
      missing values, and the standard, proleptic gregorian, noleap, 360 day and all
      leap calendars). Below 8 base years the previous per-series percentile is kept
      (no gain). Only the yearly count kernel (``TX90p`` and the other percentile count
      indices) uses the new percentile; the other bootstrap kernels only get the new
      loop order. ``ICCLIM_BOOTSTRAP_PERCENTILE=reference`` selects the previous count
      kernel.

-  [Fix] In-base years of the percentile count indices are averaged over the bootstrap
   replicates instead of being cast to boolean (issue #753).

   -  Before: the in-base years of the single-threshold percentile count indices
      (``count_occurrences``, ``TX90p``, ``TN90p``, ``TG10p``, ``TX10p``, ...) were too
      high. The exceedance of an in-base year is the average over the bootstrap
      replicates (a fraction of a day for each day), but it was cast to boolean, so a
      day counted as soon as it exceeded the percentile in any replicate. This happened
      with ``slice_mode="month"`` on the default (compiled) path, and with every slice
      mode when ``ICCLIM_BOOTSTRAP_MODE`` was set to ``default`` or ``safe``.
      ``slice_mode="year"`` on the default path was correct.
   -  Measured on synthetic data (7.5.1; random daily series with a seasonal cycle, base
      period 1993-1995, one grid cell, ``TX90p`` in days, 1993 / 1994 / 1995):
      43 / 49.5 / 45 with ``slice_mode="year"`` on the default path (the expected
      average); 56 / 69 / 57 with ``slice_mode="year"`` and ``ICCLIM_BOOTSTRAP_MODE``
      set to ``default`` or to ``safe``; and 56 / 69 / 57 for the sum of the 12 months
      with ``slice_mode="month"`` on the default path.
   -  Measured on real data (CNRM-CM6-1 ``tasmax``, ``TX90p``, base period 1961-1990,
      study period 1961-2014, ``chunks="auto"``; absolute difference in days between
      the default compiled path and ``ICCLIM_BOOTSTRAP_MODE=safe``):

      -  7.5.1, yearly, full grid, in-base years 1961-1990: maximum 6.45, mean 1.15,
         99th percentile 3.21. Years outside the base period: identical, except one
         grid point out of 70,000.
      -  With the fix, yearly, full grid, in-base years: maximum 1.66, mean 0.0056, 99th
         percentile 0.14. With ``doy_window_width=1`` on a box of latitude 30-50 N and
         longitude 0-20 E, the two paths agree to rounding (4e-14 days), for yearly and
         monthly output. With the default 5 day window a small residual remains (same
         box, yearly: maximum 0.76 days, mean 0.0023 days, 1.3 % of the values); its
         cause is not explained.
      -  Default monthly path, 7.5.1 against the fix, in-base years, full grid: the
         values change by 0.096 days on average (99th percentile 0.69, maximum 2.34);
         42 % of the values change. Years outside the base period do not change.
      -  Run time and memory are not changed by the fix within the measurement noise
         (compiled, monthly: 2398 s with the fix against 2251 s on 7.5.1; safe,
         monthly: 16067 s against 14974 s; ``sacct`` MaxRSS 2.7 GiB and 5.6 GiB in both
         cases).

      The first affected version is not measured.
   -  Now: the fractional exceedance of a single threshold is summed as it is, as in the
      compiled yearly path, for the ``year`` and ``month`` slice modes, whatever the
      value of ``ICCLIM_BOOTSTRAP_MODE`` (up to a fraction of a day around the year
      boundaries with a 5 day window). The seasonal slice modes still use the union
      (issue #756). Years outside the base period, non-bootstrap computations, the dtype
      and the units of the results are unchanged. The spell indices
      (``max_consecutive_occurrence``, ``sum_of_spell_lengths``, ``WSDI``, ``CSDI``,
      ...) and the dates of ``date_event`` keep the union of the replicates by design,
      and the combination of several thresholds is unchanged (issue #724).

*****
7.5.1
*****

date: 2026-11-24


-  [Fix] The provenance file records the reference period of a threshold in one format
   and the file a threshold was read from (issue #744, follow-ups of #728).

   -  Before: ``inputs[].threshold.reference_period`` had three formats for the same
      period: ``"01-01-2000"`` (a threshold made by ``icclim.index`` from
      ``base_period_time_range``, or a period given in that form),
      ``"2000-01-01 00:00:00"`` (a period given as datetimes) and ``"2000-01-01"``
      (a built threshold), while ``user_parameters.threshold`` was always ISO. The file
      of a threshold read from a file was not recorded, only its dimensions and shape.
   -  Now: the reference period of every threshold class (and of each part of a bounded
      threshold) is written as ISO dates, ``"YYYY-MM-DD"``, in ``inputs[].threshold``
      and in ``user_parameters.threshold``. A threshold read from a file records it in
      ``source_file``: the path that was given, or, for a Dataset or a DataArray that
      was opened from a file, the file it was opened from; it is ``null`` otherwise. The
      file takes no part in the equality or in the hash of a threshold. The output
      metadata (``history`` and the attributes) is unchanged.
   -  Measured on 7.5.0 (master at the time): the three formats. The first affected
      version is not measured.
-  [Fix] icclim no longer reads ``DatetimeIndex.dayofyear``, which pandas 3.1 deprecates
   (issue #743).

   -  Before: with pandas 3.1.1, the percentile bootstrap (for example ``TX90p``,
      ``WSDI`` or ``CD``) read ``DatetimeIndex.dayofyear`` in three places and raised
      the ``Pandas4Warning`` "will be removed in a future version" (removed in pandas 4).
      The warning was recorded in the provenance file and not shown to the user.
   -  Measured: the warning appears with pandas 3.1.1, and not with pandas 3.0.1 or
      2.2.0 (the lowest supported). The first affected version of icclim is not
      measured.
   -  Now: icclim reads ``day_of_year`` of a pandas index, which exists on every
      supported pandas, and still reads ``dayofyear`` of a ``CFTimeIndex``, which has no
      ``day_of_year`` before xarray 2026.9. The results are identical (bit for bit on ``TX90p``, with and without
      ``doy_window_width``, ``TG10p``, ``WSDI``, ``CSDI``, ``CD`` and ``R95p``).
-  [Fix] The equality of ``PercentileThreshold`` compares the operator and the
   percentile(s) (issue #726).

   -  Before: two percentile thresholds built without a query (from precomputed
      percentiles, or from the class) were equal whatever their operator, their
      percentile level or their data, so a bounded threshold could not be built from
      them: ``BoundedThreshold must be built on 2 **different** thresholds``. They also
      counted as one member of a set or one dictionary key. A threshold built from a
      query (``"> 90 doy_per"``) was not affected, as the query holds the operator and
      the value. No computation gave a wrong number because of it.
   -  Measured with ``build_threshold(operator=">", value=<90th percentiles>)`` and
      ``build_threshold(operator="<", value=<99th percentiles>)``, which compare equal
      and cannot be combined, on 6.4.0, 7.0.0, 7.1.0, 7.4.0 and 7.5.0 (the 7.5.0 result
      was taken on master 11d0546c, which differs from the 7.5.0 release only by three
      logo SVG files): all of them are affected; earlier releases were not measured.
   -  Now: the equality compares the operator, the percentile level(s) and, for
      precomputed percentiles, their data (arrays held in memory; lazy arrays are not
      loaded, they are equal only if they are the same object). The hash uses the
      operator and the levels, so equal thresholds still have the same hash. The
      equality of thresholds built from a query is not changed.
-  [Fix] The keyword arguments of ``build_threshold`` are no longer dropped when the
   threshold is a bounded query string (issue #725).

   -  Before: ``build_threshold("> 90 doy_per AND < 99 doy_per", reference_period=[...])``
      gave two percentile thresholds with no reference period, and so did the other
      keyword arguments (``doy_window_width``, ``interpolation``, ``only_leap_years`` and
      ``threshold_min_value``). A computation with such a threshold failed with "needs a
      base period". The list form (``thresholds=[...]``) kept them.
   -  Measured on 6.4.0, 7.0.0, 7.1.0, 7.4.0 and 7.5.0 (the 7.5.0 result was taken on
      master 11d0546c, which differs from the 7.5.0 release only by three logo SVG
      files): all of them are affected; earlier releases were not measured.
   -  Now: the percentile parts of a bounded query get the keyword arguments, as in the
      list form. The basic parts (for example ``"> 20 degC"``) are not changed, and
      nothing changes for a query without keyword arguments. The provenance file records
      the keyword arguments of each part.
-  [Doc] The documentation explains how to reuse opened input data and provide a base
   period (PR #741).

   -  Before: the documentation did not include this advice.
   -  Now: the documentation advises opening the input data once and always providing a
      base period.

*****
7.5.0
*****

date: 2026-11-20


-  [Fix] A call with a list of paths or of datasets no longer shows warnings that the
   user cannot act on (issue #735, PR #736).

   -  Before: since the warnings raised inside ``icclim.index`` are shown (issue #717),
      a call with a list of paths showed the ``FutureWarning`` of xarray about the coming
      change of the defaults of ``data_vars`` (``'all'`` to ``None``) and ``compat``
      (``'no_conflicts'`` to ``'override'``), and the percentile bootstrap that re-opens
      the files (for example ``WSDI``, a bounded percentile threshold or
      ``max_consecutive_occurrence`` with a percentile threshold) showed the
      ``UserWarning`` "The specified chunks separate the stored chunks along dimension
      ...", for chunks that icclim chooses. A list of datasets showed the ``compat``
      message too. An import-time message was also shown: the ``RuntimeWarning``
      "numpy.ndarray size changed, may indicate binary incompatibility" (raised when
      xarray imports ``netCDF4``, on some installations).
   -  Measured: the ``data_vars`` message with xarray 2026.2.0 and 2026.9.0, not with
      2024.11.0 (the lowest supported); the chunk message with xarray 2026.2.0 and
      2026.9.0 on synthetic files.
   -  Now: icclim gives ``data_vars="all"`` and ``compat="no_conflicts"``, which are the
      current defaults of xarray (also on 2024.11.0), to ``open_mfdataset``, and
      ``compat="no_conflicts"`` and ``join="outer"`` to the ``xarray.merge`` of a list of
      datasets, ignores the chunk message only around its own re-open of the files, and
      keeps the import-time message out of the warnings shown (it stays in the provenance
      file). The values, the variables and the attributes are not changed, and the other
      warnings are still shown.
-  [Behaviour change] The support of ``user_index`` ends in icclim 7.6.0 (issue #719, PR #731).

   -  What changes now: ``icclim.index(user_index=...)``, the ``user_indice`` spelling
      and the ``icclim.custom_index`` function emit one ``FutureWarning`` per call,
      reported at the line of your code. The result is not changed, and nothing is
      removed yet.
   -  Timeline: deprecated since 7.1.8, warning since 7.5.0, support ends in 7.6.0.
   -  Migration: use ``icclim.index`` with an ``index_name`` and thresholds, or the
      generic functions such as ``icclim.count_occurrences``. The migration recipes
      are on the documentation page "Migrate Deprecated user_index Recipes".
   -  Also changed: the warnings that icclim re-emits are reported at the line of your
      code, also when you call a generated function such as ``icclim.custom_index``
      (before, they were reported inside icclim for these functions).
-  [Known issue] Combined percentile thresholds are not paired per bootstrap replicate
   for the years inside the base period (issue #724, PR #729 and PR #732; the issue stays
   open). The affected calculations are a
   bounded threshold (for example ``"> 90 doy_per" & "< 99 doy_per"``), thresholds on
   several variables, and ``CD``, ``CW``, ``WD`` and ``WW``.

   -  What happens: each threshold is averaged over the bootstrap replicates and the
      resulting masks are then combined, instead of combining the masks of each
      replicate and averaging the counts afterwards. The counts of the years inside the
      base period can differ from combining the thresholds per bootstrap replicate, and
      ``"> 90 doy_per" & "< 90 doy_per"`` does not give zero in these years. The years
      outside the base period are not affected.
   -  Affected versions: measured on 6.4.0, 7.0.0, 7.1.0, 7.1.10 and 7.4.0, which all
      combine the thresholds this way; the other releases were not measured.
   -  Now: icclim emits one warning per call when the bootstrap runs on combined
      thresholds. The results are not changed.
-  [Fix] The provenance file (``.prov.json``) now records a readable and stable
   description of the threshold in ``user_parameters.threshold`` (issue #718, PR #728).

   -  Before: the value was Python's default object text, such as
      ``<icclim._core.generic.threshold.percentile.PercentileThreshold object at 0x...>``,
      which changes at every run. First affected version: not measured.
   -  Now: the value is a structured object (operator, value or percentiles, unit,
      kind, reference period, window width, minimum value, interpolation,
      ``only_leap_years``; for a bounded threshold the logical link and each part).
      The key name is unchanged, but the value is an object instead of a string, and
      thresholds in lists and dictionaries are described the same way. The output
      metadata (``history`` and the attributes) is unchanged.
-  [Behaviour change] The warnings raised inside an ``icclim.index`` call are now shown
   to the user (issue #717, PR #727).

   -  Before: the call recorded them for the provenance and showed only a short list,
      so most of them (for example from xarray, dask or xclim) never reached the user.
      First affected version: not measured.
   -  Now: each recorded warning is shown once, with its category, through
      ``warnings.warn``, so the standard ``warnings`` filters silence it. A few noisy
      messages the user cannot act on are still only recorded. The provenance content
      is unchanged. ``icclim.indices`` shows the warnings of its indices the same way.
-  [Behaviour change] The percentile thresholds now need a base period: the ECA&D and DCSC
   percentile indices and the generic indicators with a percentile threshold raise an
   ``InvalidIcclimArgumentError`` when none is given (issue #697, PR #699).

   -  Before: without ``base_period_time_range`` the percentiles were computed on the
      whole original dataset, not on the studied period (``time_range``), so the result
      depended on how much data the file held.
   -  Affected: ``TG90p``, ``TN90p``, ``TX90p``, ``TG10p``, ``TN10p``, ``TX10p``,
      ``WSDI``, ``CSDI``, ``R75p``, ``R75pTOT``, ``R95p``, ``R95pTOT``, ``R99p``,
      ``R99pTOT``, ``CD``, ``CW``, ``WD`` and ``WW`` (ECA&D), ``TX10``, ``TX90``,
      ``TN10``, ``TN90``, ``R99``, ``PFL90`` and ``FF98`` (DCSC), and the generic
      indicators whose threshold is a percentile (``doy_per`` or ``period_per``), for
      example ``count_occurrences`` with ``"> 90 doy_per"``. ``icclim.indices`` raises
      before computing anything for a group that contains one of them, unless
      ``ignore_error=True``, which skips them.
   -  What to pass: ``base_period_time_range``, for example
      ``["1961-01-01", "1990-12-31"]`` (the ECA&D convention is a 30-year base period
      such as 1961-1990). The generic functions (such as ``icclim.count_occurrences``) do
      not take ``base_period_time_range``: build the threshold with
      ``build_threshold("> 90 doy_per", reference_period=[...])``, or use
      ``icclim.index``.
   -  Also changed: ``icclim.index`` now gives its ``base_period_time_range`` to a
      percentile threshold object built without a reference period (before, a single
      threshold object ignored it), so that passing the base period always works.
   -  The request is checked before any data is opened.
   -  Not changed: ``PQ90`` and ``PQ99`` (they compute the percentile of the studied
      data), the DCSC indices with a normal, ``SPI3`` and ``SPI6`` (they already raise
      without a base period) and the legacy ``user_index``.
   -  Measured on 40 years of synthetic daily data with a 10-year ``time_range``, on icclim
      6.4.0, 6.5.0, 7.0.0, 7.0.5, 7.1.0, 7.1.10, 7.2.0, 7.3.7 and 7.4.0: without a base
      period, ``TX90p``, ``WSDI`` and ``R95p`` gave a different result from the same call
      on the data trimmed to the 10 years on every one of these versions, because the
      percentiles came from the 40 years.
   -  Measured on icclim 7.0.5 with an explicit base period: ``R75p``, ``R75pTOT``,
      ``R95p``, ``R95pTOT``, ``R99p`` and ``R99pTOT`` ignored it (the result was the same
      with and without it), and used it from 7.1.0. For ``CD``, ``CW``, ``WD`` and ``WW``
      the temperature percentile received the base period on 7.0.5 but the precipitation
      percentile did not and was computed on the whole dataset; from 7.1.0 both received
      it.
-  [Behaviour change] ``icclim.indices`` no longer computes an index from the only data
   variable of the dataset when the variable the index needs is missing (issue #696,
   PR #704). A direct ``icclim.index`` call keeps this fallback and now warns.

   -  Before: when a dataset had exactly one data variable, every index computed with
      ``icclim.indices`` used it, silently, whatever the index needs. With a dataset that
      only holds ``tasmax``, ``TNn`` was the minimum of ``tasmax`` and ``TN90p`` was
      computed from the maximum temperature, with no error and no warning (CMIP6 files
      opened with ``decode_coords="all"`` have one data variable, the bounds being
      coordinates).
   -  Measured on icclim 5.2.2, 5.3.0, 6.0.0, 6.4.0, 7.0.0 and 7.4.0, with ``TNn`` on a
      dataset that only holds ``tasmax``: 5.2.2 raised an error, and 5.3.0, 6.0.0, 6.4.0,
      7.0.0 and 7.4.0 computed it from ``tasmax``. The fallback exists from 5.3.0
      (2022-07-06).
   -  Now: ``icclim.indices`` fails for an index whose variable is not found by name or
      by ``var_name``, with an error that names the variable it expects, or skips it with
      a warning when ``ignore_error=True`` (PR #703). The indices whose variable is found
      are computed as before.
   -  Direct call: ``icclim.index`` (and the single-index functions such as
      ``icclim.txx`` or ``icclim.dcsc.ff98``) still use the only data variable when no
      variable has the expected name, and now emit a ``UserWarning`` that names the
      variable and the index.
   -  Keep the old behaviour: pass ``var_name`` (``icclim.indices(group, in_files=ds,
      var_name="tasmax")``), or call ``icclim.index`` for each index.
-  [Fix] ``icclim.dcsc.ff98`` failed with "Could not build threshold from 1 kn" when pint
   does not define the unit symbol ``kn``, which is the case of pint 0.25 (installed with
   xclim 0.56.0, the lowest versions allowed by ``pyproject.toml``) and older (issue #700,
   PR #701).

   -  Affected: the generated function ``icclim.dcsc.ff98`` from 7.0.5 to 7.4.0
      (7.0.0 to 7.0.4 wrote the minimum value as ``1 kt`` or ``1 knot``), with
      a pint older than 0.25.1. ``icclim.index(index_name="FF98", ...)`` was not
      affected: it uses ``1 knots`` from the registry.
   -  Now: the generator writes the minimum values of the generated thresholds with
      the long unit names (``1 knot``, ``1 millimeter / day``), which every pint and
      xclim version accepts, and a test parses every threshold of the generated
      functions.
-  [Fix] ``icclim.indices(..., ignore_error=True)`` now warns about each index it skips
   (issue #695, PR #703).

   -  Before: the warning was recorded and never shown, so the user could not tell which
      indices were missing from the result.
   -  Now: one ``UserWarning`` per skipped index names the index and gives the exception
      type and message, for example "Could not compute TR, it is skipped
      (InvalidIcclimArgumentError: ...)".
   -  Not changed: the returned Dataset, and the behaviour with ``ignore_error=False``,
      which raises at the first failing index.
-  [Fix] A percentile threshold built with a list as ``reference_period`` no longer fails
   with ``TypeError: unhashable type: 'list'`` when the thresholds of several variables
   are combined (issue #714, PR #715).

   -  Before: ``icclim.count_occurrences(in_files={"tasmax": {"study": tasmax,
      "thresholds": build_threshold("> 90 doy_per", reference_period=[...])}, "tasmin":
      {...}})`` raised the error when the reference period overlaps the study period,
      and so did a bounded threshold made of two percentiles. A tuple worked.
   -  Measured with this call: 7.1.0 gives the same result with a list and a tuple;
      7.1.10 and 7.4.0 fail with a list and work with a tuple. 7.1.7 fails with a
      different error for both (``unsupported operand type(s) for &``), so it does not
      show this problem. The code that fails first appears in 7.1.8, which is not on
      PyPI: 7.1.10 is the first release measured.
   -  Now: the reference period of a percentile threshold is stored as a tuple, so a list
      and a tuple give the same threshold and the same result. ``base_period_time_range``
      and ``time_range`` were not affected: they give the same result as a list or a
      tuple in ``icclim.index``, ``icclim.indices`` and the ECA&D functions.
-  [Fix] ``hash()`` of a threshold no longer raises ``TypeError: unhashable type:
   'Operator'``, so a threshold can be a dictionary key or a member of a set (issue #716,
   PR #723).

   -  Before: ``hash(build_threshold("> 90 doy_per"))`` and the same call with a basic or
      a bounded threshold raised the error, because the operator, the logical link and
      the quantile interpolation are dataclasses without a hash.
   -  Measured with ``hash(build_threshold(...))`` on a basic threshold (``"> 25 degC"``),
      a percentile threshold (``"> 90 doy_per"``) and a bounded threshold (``">= 18 degC
      AND <= 30 degC"``): 6.4.0 and 7.0.0 raise ``TypeError: unhashable type`` with the
      class of the threshold (``'BasicThreshold'``, ``'PercentileThreshold'`` and
      ``'BoundedThreshold'``); 7.1.0 raises ``TypeError: unhashable type: 'Operator'``
      for the basic and the percentile threshold, and an ``AttributeError`` for the
      bounded threshold; 7.4.0 raises ``TypeError: unhashable type:
      'Operator'`` for the three. Earlier releases were not measured.
   -  Now: the hash of each threshold class uses the fields that its equality compares,
      so equal thresholds have the same hash (this includes a reference period given as a
      list or as a tuple). The equality of the thresholds is not changed. The ECA&D and
      DCSC indices that have a threshold can be hashed too; ``GSL``, ``SPI3`` and ``SPI6``
      cannot yet, their indicator classes define no hash on purpose.
-  [Documentation] Documentation examples that did not run, or that had a wrong
   attribute, syntax or import, are corrected (generic recipes, ECA&D recipes, index API
   and DCSC pages), and the recipes of the page "Migrate Deprecated user_index Recipes"
   are rewritten with the current API (issues #698, #708, #710 and #711, PR #706, #709,
   #712 and #713). No change of the results.

*****
7.4.0
*****

date: 2026-11-17


-  [Behaviour change] Since 7.4.0, ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``,
   ``PXCWD`` and ``max_consecutive_occurrence`` default to ``run_index="last"``: a run
   crossing an output-period boundary is counted in the period where it ends (issue #580).

   -  Before: until 7.3.x a run was credited to the period where it starts.
   -  Keep the old behaviour: pass ``run_index="first"`` for the pre-7.4.0 result, or
      ``split_runs_at_period_boundary=True`` to cut the spell at the year boundary and get
      ``[92, 120]``.
   -  Details: this applies to every output frequency, including months and seasons: a
      January 25--February 5 run is ``[12, 0]`` with ``run_index="first"``, ``[0, 12]`` by
      default, and ``[7, 5]`` when split. The ECA&D example of a dry spell from December
      2000 to January 2001 therefore counts toward 2001. With yearly output, a dry spell
      from 2001-10-01 through 2002-04-30 changes from ``[212, 0]`` under the old default
      to ``[0, 212]``.
   -  Convention: for ``CDD`` and ``CWD`` this follows the ECA&D ATBD v11 (section 5.1 and
      pp. 20--21), the ETCCDI definitions, the RClimDex manual (Appendix C) and
      climdex.pcic; for ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and the generic function it
      is icclim's own convention, applied for consistency, and the ATBD does not require
      it.
   -  A notice is printed on stdout once per process and per index (PR #633), instead of
      at every call, and starts with "Since icclim 7.4.0, <index> defaults to
      run_index="last""; passing ``run_index`` explicitly prints nothing.
   -  Affected: scripts that read the standard output of these indices.
-  [Behaviour change] Size of the change, on CMIP6 data (1976-2014, global grid;
   ACCESS-CM2 for ``CDD`` and ``CWD``, CNRM-CM6-1 for ``CFD`` and ``CSU``): the share of
   values that differ between ``"first"`` and ``"last"`` is, for yearly and monthly
   output, 22% and 46% for ``CDD``, 5% and 19% for ``CWD``, 28% and 10% for ``CFD``, and
   12% and 11% for ``CSU`` and ``max_consecutive_occurrence``.

   -  Between 80% and 99% of the changed values differ by more than one day.
-  [Behaviour change] Periods that no run starts or ends in (issue #580 and PR #661). With
   ``"first"`` and ``"last"``, a period with no event is 0, and a period wholly covered by
   a run credited to another period is ``NaN`` (not reported), as in ETCCDI and the ATBD
   for ``CDD`` and ``CWD``; with ``split_runs_at_period_boundary=True`` every period has a
   value.

   -  Details: with ``"first"`` and ``"last"`` a value can be longer than its period: at a
      polar grid point with frost on every day of 1976-2014, ``CFD`` is a single run of
      14,245 days credited to one period, while with the split option it is 365 days per
      year (366 in a leap year). The share of values longer than their period is, for
      yearly and monthly output, 0.75% and 7.9% for ``CDD``, 2.9% and 3.7% for ``CFD``,
      and 1.3% and 4.2% for ``CSU``.
   -  The docstrings and the how-to page "Attribute or split longest runs" say how these
      periods are counted, and tests lock the behaviour in.
-  [change] Python 3.10 is no longer supported (``requires-python >=3.11``) and the
   minimum versions of the dependencies are raised (issue #586, PR #630).

   -  The previous minimums could not be installed together or did not work.
   -  The new minimums are the versions the test suite works with, measured with the
      lowest versions the resolver can pick on Python 3.11: ``numpy>=1.24`` (was 1.21),
      ``pandas>=2.2.0`` (was 1.3.0), ``xarray>=2024.11.0`` (was 2022.6.0),
      ``xclim>=0.56.0`` (was 0.45.0), ``dask[array]>=2024.11.1`` (was 2022.2.0),
      ``zarr>=2.12.0`` (was 2.11.0), ``cftime>=1.6.2`` (was 1.5.0), ``dateparser>=1.1.4``
      (was 1.1.0), ``pint>=0.25`` (was 0.20) and ``typing-extensions>=4.5.0`` (was 4.0).
   -  ``pint`` older than 0.25 converts 1 mm/day to ``kg m-2 s-1`` with an error of one
      ulp, so a daily value exactly equal to a converted threshold could be lost; ``pint``
      0.25 needs Python 3.11.
   -  Affected: installations on Python 3.10 or that pin a dependency below the new
      minimums.
-  [enh] ``HI`` (Huglin Index) and ``BEDD`` (Biologically Effective Degree Days) follow
   the ATBD v11 (issues #637 and #638, part of #204).

   -  66 of the 75 ECA&D indices are implemented, the others are followed in issue #204.
   -  both sum from 1 April to 30 September, in degree_Celsius day.
   -  ``HI`` (PR #640)

      -  formula: the sum of ``((TG - 10) + (TX - 10)) / 2 * K`` with ``K`` the daylength
         coefficient of the latitude of the ATBD: 1.00 up to 40 N and 1.02 to 1.06 for
         each band of two degrees up to 50 N, each band including its upper boundary (K =
         1.02 at 42 N); the docstring and the documentation give the six values of K and
         the tests cover the boundaries of the bands.
      -  domain: the index is defined for the northern hemisphere only: the result is
         missing below 0 and above 50 degrees north (PR #655, issue #653).
      -  inputs: ``icclim.hi`` needs the daily mean and maximum temperature and reads the
         latitude from the coordinates of the data.
      -  difference from xclim: it differs from xclim's ``huglin_index``, which clips each
         day at 0 and uses a coefficient set by its ``cap_value`` above 50 N: the ATBD sum
         has no clipping and gives no value above 50 N.

   -  ``BEDD`` (PR #641)

      -  formula: the sum of ``min(max((TX + TN) / 2 - 10, 0), 9)``.
      -  inputs: ``icclim.bedd`` needs the daily minimum and maximum temperature and no
         latitude.
      -  difference from xclim: it is the definition of xclim's
         ``biologically_effective_degree_days`` with ``method="icclim"`` and
         ``end_date="10-01"``, except that a period without any valid day from April to
         September is missing instead of 0.
-  [compat] Tested with xclim 0.56 (lowest), 0.60 and 1.0, xarray 2026.2 or later, and
   pint 0.25 or later (PR #631).

   -  SciPy is not a direct dependency; with ``ICCLIM_BOOTSTRAP_MODE=default``, the
      bootstrap interpolation of xclim is still affected by the SciPy 1.18.1 behaviour
      change described in the 7.3.5 notes.
-  [compat] Validation: the results on CMIP6 data are identical to those of 7.3.3 and
   7.3.6, with xclim 0.60 and 1.0, except for the changes above (see "How the indices are
   validated", PR #657).

   -  The comparison was repeated on real data for the candidate 19b40a3f (CNRM-CM6-1
      ``tasmax`` and ``tasmin``, ACCESS-CM2 precipitation, full grid, 1976-2014, xclim
      0.60.0 and 1.0.0): 104 comparisons of 7.3.6 against the candidate, 96 bit-identical
      and 8 different as expected (``CDD`` and ``CWD``, year and month, in both
      environments, from the ``run_index`` default), none unexpected.
   -  ``TRAV`` equals the absolute value of the previous ``TRAV``, ``HI`` and ``BEDD``
      agree between the two environments, and the speed of the yearly ``SU`` is unchanged
      (median 47.3 s for 7.3.6, 45.9 s for the candidate).
   -  Changes made after the validated candidate: the notice for time-contiguous Dask
      input (PR #685), the chunking of input that is not backed by dask before the unit
      conversion (PR #689), updates of the CI lock file and the version bump; a check on
      the real file after PR #689 gave identical results (SU and TG) for a path string, a
      list, and a dataset with and without chunks.
-  [perf] The speed of the ordinary indices on a full CMIP6 grid, measured on 7.3.6 and
   on the candidate 19b40a3f, is unchanged (59 s against 62 s for the yearly ``TG``, 45 s
   against 44 s for ``rx5day``, same input and node).
-  [perf] Peak memory and speed depend on how the input is opened.

   -  Measured: on a 128x256 grid of daily data, on one node, for 30 to 165 years: opening
      the files with their own chunks (one time step each in this test, ``chunks={}``;
      icclim then rechunks them to auto-sized chunks) used less memory and was 1.4 to 1.7
      times slower than opening them with ``chunks="auto"``, and the difference in memory
      grows with the length of the series (count index, 165 years: 44 s and 3.9 GiB with
      ``"auto"``, 73 s and 1.7 GiB with the file chunks).
-  [perf] Percentile indices with a bootstrap over the years outside the base period are
   the slowest case.

   -  The time grows with the number of grid points and with the number of years outside
      the base period (measured; the mechanism is not established): on a full 128x256
      grid, about 45 minutes for 60 years and 2.2 hours for 165 years (annual ``TX90p``,
      30-year base period, auto-sized chunks).
-  [enh] A notice is printed once per process when a Dask-backed input has one chunk, or
   very long chunks, along time: its largest chunk is above eight times dask's
   ``array.chunk-size`` (1 GiB with the default) (PR #685).

   -  Measured: on CMIP6 data (128x256 grid, daily) such inputs used 18 to 32 GiB and took
      about 1,700 s where chunks of 1024 days took under 90 s.
   -  The notice advises reopening the data with ``chunks="auto"`` or ``chunks={"time":
      1024}``, or, if one chunk is needed, selecting the period before chunking (30 years
      selected after chunking a 165-year file: 1,855 s; selected first: 342 s;
      ``chunks="auto"``: 13.7 s; one run each, count index, 30 years, one file, warm page
      cache).
   -  The input and its chunks are not modified, and there is no new parameter: rechunking
      the time axis did not reduce the time or the memory on that file.
-  [doc] The page "Chunk data and parallelize computation" states what icclim does with
   the chunks of the input (rechunk below 1/8 of ``array.chunk-size``, keep, keep with a
   notice above 8 times), the measured time and memory of ``chunks="auto"``,
   ``chunks={"time": 1024}`` and the native chunks (RAM is the hard limit), and the cost
   of time-contiguous chunks (PR #685).

   -  It also states that the memory budget of the percentile bootstrap,
      ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default ``2GB``), is a budget given to the
      estimator, not a cap: the measured peak was 13.4 GiB for a 30-year study period
      equal to the base period (6.7 times the budget), 1.05 to 1.5 times for 60 years and
      1.2 to 2.2 times for 165 years.
   -  The 30-year case is not explained yet and is being investigated.
-  [test] Independent reference calculations now cover all 66 implemented indices (PR #539
   and the following pull requests); a registry-wide test checks the equivalence of
   inputs in K, degC and degF, and in kg m-2 s-1 and mm/day (PR #642).
-  [meta] ``environment.yml`` and the installation notes match ``pyproject.toml`` (PR
   #664); citation metadata and the concept DOI badge (PRs #588, #591, #592 and #593).
-  [doc] The documentation states the positional order of ``var_name`` for the indices
   with two variables whose result depends on it (issue #683): ``DTR`` (mean of
   ``TX - TN``), ``ETR`` (``max(TX) - min(TN)``; swapped, a different quantity, not the
   opposite), the generic ``mean_of_difference`` and ``difference_of_extremes``
   (first and second variable), ``difference_of_means`` with two variables (study minus
   reference), and ``CD``, ``CW``, ``WD`` and ``WW`` (temperature, then precipitation).
   Each has its formula and an example call in its docstring and on the documentation
   page. ``vDTR``, ``HI`` and ``BEDD`` do not depend on the order. No change of the
   results.
-  [fix] A temperature equal to a threshold in another unit is now equal to it (issue
   #675).

   -  pint converts 77 degF to 25.000000000000057 degC, so with float64 data in degrees
      Fahrenheit a value exactly at a threshold was counted as above a strict ``>``
      threshold (and 25 degC was converted to 76.99999999999993 degF, so a threshold given
      in degrees Fahrenheit was missed by ``>=`` on data in degrees Celsius).
   -  It concerns all the indices with a temperature threshold, the ECA&D ``SU``, ``TR``,
      ``CSU``, ``FD``, ``CFD`` and ``ID``, the DCSC ``SD``, ``TX35``, ``TR``, ``TNFD`` and
      ``TXFD``, and the generic indices with a threshold.
   -  The temperatures compared with such a threshold, and the converted thresholds, are
      rounded to 10 decimals; the percentile thresholds are not changed.
   -  The rounding applies to float64 temperatures only (float32 data and float32
      thresholds are not modified) and only values within 5e-11 of a threshold are
      affected, the values exactly at a threshold in degrees Fahrenheit; data in K or in
      degC are not affected.
   -  Affects the 7.x releases, not changed in 7.3.x.
-  [fix] The DCSC indices ``PQ90`` and ``PQ99``, and the generic ``percentile``, no longer
   have the placeholder ``"todo"`` as ``standard_name``, ``long_name`` and
   ``cell_methods`` (issue #676).

   -  The ``standard_name`` is the one of the input variable (``precipitation_flux``), as
      for the other statistics; the ``long_name`` is "Percentile of the daily
      precipitation for each year." and the ``cell_methods`` is ``time: percentile over
      days``.
   -  The template of ``difference_of_count_occurences``, which no index uses, has no
      placeholder either.
   -  Metadata only: the values do not change.
-  [Behaviour change] The DCSC index ``TRAV`` (mean of the daily thermal amplitude) is now
   the absolute value of the mean of ``TX - TN`` (issue #668).

   -  It is always positive and it does not depend on the order of ``var_name``.
   -  The results that were negative are now positive: they were the calls without
      ``var_name`` (the inputs were declared as ``TN``, ``TX``, so the sign has been
      reversed since 7.0.0) and the calls with ``var_name=["tasmin", "tasmax"]``. The
      calls with ``var_name=["tasmax", "tasmin"]`` gave and still give the same result.
   -  The absolute value is taken on the mean of each period, per grid point, not on each
      day; the data are not checked, so a ``TRAV`` computed on inconsistent data (``TX``
      below ``TN`` everywhere) is positive and not flagged.
   -  It uses the new generic function ``absolute_mean_of_difference``.
-  [enh] New generic function ``icclim.absolute_mean_of_difference`` (and the generic
   index ``absolute_mean_of_difference`` of ``icclim.index``): the absolute value of the
   period mean of the daily difference of two variables, computed for each grid point on
   the mean of the period, not on each day.

   -  The result is never negative and does not depend on the order of the two variables.
   -  It is the function of the DCSC ``TRAV`` (issue #668).
   -  ``mean_of_difference`` is not changed.
-  [fix] The DCSC index ``FFAV`` can compare the study period with a reference period
   taken from the same input series (issue #673).

   -  ``icclim.dcsc.ffav`` raised ``InvalidIcclimArgumentError`` ("It does not make sense
      to resample the reference variable...") because it did not expose
      ``sampling_method``, and the default ``"resample"`` is refused for a reference
      period.
   -  ``sampling_method`` is now an argument of ``ffav``, and its default is
      ``"groupby_ref_and_resample_study"``, the method that accepts a reference period.
   -  For yearly output the result is the mean of the year minus the mean of the reference
      period. For monthly and seasonal output the method compares each month or season
      with the mean of the same month or season of the reference period; whether this is
      the convention of DRIAS is not decided here.
   -  No result changes for the calls that already worked.
-  [fix] ``CDD``, ``CWD``, ``CFD``, ``CSU`` and ``max_consecutive_occurrence`` (issue
   #542, PR #550), and ``TNCWD`` and ``TXHWD`` (DCSC) and ``WSDI`` and ``CSDI`` (ECA&D)
   (issue #669), return their dimensions in the order of the input, with ``time`` where
   the input has it.

   -  Behaviour change in the layout only, the values do not change.
   -  Details: with xclim 0.60.0 and later these results had ``time`` after the spatial
      dimensions, whatever the input; xclim 0.45.0 already kept the order of the input.
      Before: an input ordered ``(time, lat, lon)`` gave ``(lat, lon, time)`` and an input
      ordered ``(lat, lon, time)`` gave ``(lat, lon, time)``. Now: ``(time, lat, lon)``
      and ``(lat, lon, time)``.
   -  Not concerned: ``date_event=True`` results, where ``time`` stays the first dimension
      whatever the order of the input.
   -  Update: code that selects these results by axis position instead of by dimension
      name has to be updated.
   -  Affected (``CDD``, ``CWD``, ``CFD``, ``CSU``, ``max_consecutive_occurrence``):
      7.1.10, 7.2.0, 7.3.1 and 7.3.3 (run with xclim 0.60.0), and 7.3.4. The fix for
      ``TNCWD``, ``TXHWD``, ``WSDI`` and ``CSDI`` is not made in 7.3.x.
-  [doc] The logo of the README no longer shows a version number (issue #659).

   -  The PyPI page of a release showed the logo of 7.3.4, because the logo with the
      version is regenerated only on master, whose version did not change for 7.3.5 to
      7.3.7, while the text of the page is fixed at upload.
   -  The README uses a copy of the logo without the version; the logos of the
      documentation are unchanged.
-  [fix] The fixes of issues #603 (percentile thresholds and SciPy 1.18.1), #616, #620, #617,
   #643 and #644 (DCSC indices and the generic ``excess`` and ``deficit``) were released in
   7.3.5, 7.3.6 and 7.3.7; see their notes.
-  [fix] ``date_event=True`` now works with ``max_consecutive_occurrence`` and the indices
   built on it (``CDD``, ``CWD``, ``CFD``, ``CSU``) on non-standard calendars such as
   ``noleap``, ``360_day`` or ``all_leap`` (issue #574).

   -  It raised ``TypeError: operand type(s) all returned NotImplemented from
      __array_ufunc__``.
   -  Affected: 7.2.0 and later, for input with a cftime calendar.
-  [fix] ``split_runs_at_period_boundary`` is now applied by ``WSDI``, ``CSDI``,
   ``TXHWD``, ``TNCWD`` and ``sum_of_spell_lengths`` (issue #614).

   -  It was accepted by ``icclim.index`` and ignored.
   -  With the option, runs are cut at every output period boundary first, then only the
      pieces of at least the minimum spell length (6 days for ``WSDI`` and ``CSDI``) are
      kept: a 10-day spell from 28 December to 6 January gives ``[0, 6]`` with yearly
      output instead of ``[10, 0]``.
   -  The option is now an argument of ``icclim.wsdi``, ``icclim.csdi``,
      ``icclim.sum_of_spell_lengths``, ``icclim.dcsc.txhwd`` and ``icclim.dcsc.tncwd``.
   -  The default behaviour is unchanged.
-  [fix] ``vDTR`` now excludes the difference between the last day of one output period
   and the first day of the next, as required by ECA&D ATBD v11 section 5.3.11 (issue
   #599).

   -  This causes a small value change for every period after the first.
   -  icclim continues to average over the number of valid within-period differences; it
      does not use the ATBD formula's denominator of all days in the period.
-  [perf] Input that is not backed by dask (a single path string, a dataset opened without
   chunks, in-memory numpy data) is chunked with ``"auto"`` right after the ``time_range``
   selection and before the unit conversion (issue #688, PR #689).

   -  Before, an index with a threshold read and converted the whole data, including the
      years outside ``time_range``: for a 30-year ``SU`` on a 128x256 grid and a file of
      60,265 steps, 31.5 GiB, against about 1.5 to 2 GiB with the data given as a list or
      as a dataset with dask chunks.
   -  Measured on 7.3.7 and on master before this PR; earlier versions were not tested.
   -  Workaround before 7.4.0 (the problem was measured on 7.3.7; earlier versions were
      not tested): pass the data as a list of one path, or as a dataset with dask
      chunks (for example ``chunks="auto"``); both used about 1.5 to 2 GiB in the
      measurement above.
   -  The results are identical up to floating-point rounding (counts and dates are
      exact).

*****
7.3.7
*****

date: 2026-11-12


-  [fix] The DCSC indices that use a normal (``TXND``, ``TNHT``, ``TNND``, ``TNCWD`` and
   ``TXHWD``) no longer raise ``DimensionalityError`` ("cannot convert from
   delta_degree_Celsius to degree_Celsius") when the input is in degrees Celsius or
   Fahrenheit (issue #617). The offset of 5 degrees is now converted as a temperature
   difference of the input unit, so input in K, degC and degF gives the same result.
   Affected: every release since 7.0.0 that has the DCSC indices, with input not in K.
-  [fix] The generic ``excess`` and ``deficit`` no longer raise ``KeyError: 'units'`` on a
   precipitation with xarray 2026.2 and later (issue #644). The units of the result are
   taken from the studied variable instead of from the subtraction of the threshold,
   whose attributes recent xarray versions drop when the texts of the units differ
   ("mm/day" and "mm d-1").
   Affected: every release with ``excess`` and ``deficit``, with xarray 2026.2 or later.
-  [fix] The DCSC indices ``PQ90`` and ``PQ99`` no longer raise ``DimensionalityError``
   (issue #643). They are the 90th and 99th percentile of the daily precipitation, in
   mm/day (DRIAS: "q90 des précipitations totales quotidiennes"); their output unit was
   declared as a percent, which a precipitation cannot be converted to.
   Affected: every release since 7.0.0 that has the DCSC indices.

*****
7.3.6
*****

date: 2026-11-10


-  [fix] The DCSC indices ``TXHWD``, ``TNCWD`` and ``TNND`` returned wrong values
   (issue #616). They are now defined as in the DRIAS catalogue: ``TXHWD`` counts the
   days with ``Tx >= normal + 5°C`` and ``TNCWD`` the days with ``Tn <= normal - 5°C``,
   both in spells of more than 5 consecutive days (at least 6 days), and ``TNND`` the
   days with ``Tn <= normal - 5°C``. They were declared with the operator ``<`` and the
   offset +5°C, so ``TXHWD`` counted the days that were not warm and ``TNCWD`` and
   ``TNND`` counted almost every day. The French definitions were corrected too.
   Affected: every release since 7.0.0 that has the DCSC indices.
-  [fix] The DCSC indices ``TXND`` and ``TNHT`` now count the days with
   ``Tx >= normal + 5°C`` and ``Tn >= normal + 5°C`` as in the DRIAS catalogue
   (issue #620). They used a strict ``>``, so days exactly at the threshold were not
   counted. The French definitions were corrected too.
   Affected: every release since 7.0.0 that has the DCSC indices.

*****
7.3.5
*****

date: 2026-11-10


-  [fix] Percentile thresholds are now adjusted to the calendar with icclim's exact
   interpolation (issue #603). With SciPy 1.18.1 (Python 3.12 or later) the previous
   code, present since 7.0.0, could return different exceedance counts for
   non-bootstrapped percentile indices and for the legacy bootstrap path: in a test
   case the monthly ``TX90p`` went from 6 to 9 days, and the legacy bootstrap from 0 to
   30 days. The default bootstrap path of 7.2 and 7.3 was not affected. The exact
   interpolation is not used inside xclim's own bootstrap: with the diagnostic setting
   ``ICCLIM_BOOTSTRAP_MODE=default`` and SciPy 1.18.1, the percentile bootstrap still
   uses xclim's own interpolation, which is affected. Results with SciPy 1.17.x are
   unchanged. Users of earlier
   versions on that stack should upgrade.

*****
7.3.4
*****

date: 2026-11-08


-  [fix] Support xclim 1.0 (PR #579). xclim 1.0.0 removed ``xclim.indices``
   (moved to ``xclim.compute``), renamed the ``op`` argument of
   ``growing_season_length`` to ``condition``, and returns a ``Dataset`` from
   its indicators. icclim 7.3.3 and earlier declare ``xclim>=0.45.0`` without
   an upper bound, so a fresh install picks up xclim 1.0.0. With it, ``CDD``
   raised ``ModuleNotFoundError: No module named 'xclim.indices'`` and ``GSL``
   raised ``TypeError: select_time() got an unexpected keyword argument 'op'``
   (run on 7.3.3 with xclim 1.0.0). The other 7.x releases were not tested with
   xclim 1.0.0. The test suite passes with xclim 0.60.0 and xclim 1.0.0.
-  [fix] ``difference_of_means`` no longer returns NaN everywhere when
   ``sampling_method="groupby_ref_and_resample_study"`` is used with a
   reference given as a separate input that covers another period (issue #571,
   PR #572). The completeness check combined the masks of the study and of the
   reference, so with disjoint periods every output period was masked, without
   any error or warning. Now only the study variable decides which output
   periods are complete. Affected: 7.2.0, 7.3.0, 7.3.1, 7.3.2 and 7.3.3 (run on
   a study 2002-2003 against a reference 2000-2001; 7.1.10 returns the expected
   values). Results computed with these releases for such a call should be
   recomputed; ``allow_missing_periods=True`` restored the values.
-  [fix] Threshold queries that cannot be tokenized, such as
   ``"Coco l'asticot"``, now raise ``InvalidIcclimArgumentError`` on
   Python 3.13. The tokenizer of Python 3.13 makes pint raise
   ``tokenize.TokenError``, which was not caught (PR #570).
-  [perf] Keep the Dask chunks of caller-provided arrays when they are
   reasonably large, instead of rechunking with ``"auto"`` (PR #518). Arrays
   whose largest chunk is smaller than 1/8 of ``array.chunk-size`` (16 MiB with
   the default), and eager arrays, are still chunked with ``"auto"``: with
   one chunk per daily file the preserved chunks made some indices 3 to 7 times
   slower. Results are unchanged.
-  [enh] Add opt-in NetCDF4 compression and stored chunk encoding through
   ``ICCLIM_OUTPUT_COMPRESSION_LEVEL`` and ``ICCLIM_OUTPUT_CHUNKS``. The default
   output is unchanged (PR #518).
-  [perf] Compute the per-period reducers with vectorized reductions instead of
   Python loops over the periods: maximum and minimum with ``date_event``,
   count with ``date_event`` and consecutive occurrences with dates (PR #573).
   On the ACCESS-CM2 benchmark the date-event indices go from about 2 hours to
   about 1 minute, with identical results. ``date_event`` with ``txx`` and
   ``tnn`` now also works on non-standard (cftime) calendars. The dated
   ``max_consecutive_occurrence`` on cftime calendars still fails (issue #574).
-  [enh] New option ``split_runs_at_period_boundary`` for ``max_consecutive_occurrence``
   and the ECA&D indices ``CDD``, ``CWD``, ``CFD`` and ``CSU`` (issue #543, PRs #547 and #585).
   No change by default (``False``): a run of consecutive days that crosses the end
   of an output period is still counted whole in the period where it starts
   (``run_index="first"``, the default) or where it ends (``run_index="last"``), and
   the other period gets no credit for the days of that run, so its value can be 0.
   With ``split_runs_at_period_boundary=True`` the runs are cut at the boundary of
   every output period and each period gets the longest run found inside it. For
   daily data from 2001 to 2002 with frost days from 2001-10-01 to 2002-04-30 and a
   yearly output, ``CFD`` is ``[212, 0]`` by default (``[0, 212]`` with
   ``run_index="last"``) and ``[92, 120]`` with the option. The output dimension
   order is the same with and without the option. ``sum_of_spell_lengths`` and the
   indices built on it (``WSDI``, ``CSDI``) are not concerned by the option.
-  [doc] Explain in the completeness how-to why counting indices returned 0 over
   cells without any data before 7.2 (a comparison with NaN is never true), why
   they now return NaN, and how to keep the old behaviour with
   ``completeness="none"`` (PR #575).
-  [test] Add an isolated non-bootstrap performance matrix reporting graph
   construction, task count, scheduler calls, wall time and peak RSS across
   workloads, input layouts and chunking policies.
-  [test] Add matching Kraken real-data workloads and a slow synthetic-cube
   memory regression test.
-  [test] Add metamorphic property tests (PR #578).

*****
7.3.3
*****

date: 2026-11-04


-  [fix] Make the interpolation of calendar-day percentile thresholds from 365
   to 366 days exact (PR #566). With SciPy 1.18.1, ``interp1d`` returns
   inexact values for constant multi-dimensional data (scipy/scipy#26609), so
   ``DataArray.interp``, which icclim used through xclim's
   ``adjust_doy_calendar``, turned neighbouring thresholds of exactly 10.0 into
   values such as 10.000000000000002 or 9.999999999999998. Observations that tie
   with a threshold, for example temperatures reported to 0.1 degC, were then
   counted as exceeding it in count-type percentile indices such as ``TX90p``.
   In a test with temperatures rounded to 0.1 degC over 30 years, the summed
   ``TX90p`` and ``TX10p`` counts were 25970 instead of 25926 (44 additional
   exceedance days). Affected: 7.2.0, 7.3.0, 7.3.1 and 7.3.2 installed with
   SciPy 1.18.1 (run on a day-of-year percentile count test; SciPy 1.17.1 gives
   the exact result). Results computed with SciPy 1.18.x should be recomputed.
   Other SciPy 1.18 releases were not tested.
-  [fix] Compute the calendar-day percentile windows with wrap-around at the
   edges of the percentile base period, for nominal and bootstrap thresholds,
   with the same thresholds in eager and chunked execution (issue #559,
   PR #564). Before, the 5-day window of the first and last days of the base
   period was truncated, which left ``CD``, ``WD`` and ``WW`` one day off in the
   independent check. Behaviour change: thresholds for the first and last days
   of the year can change slightly, and day-of-year percentile indices with
   them; period percentiles do not change. Affected: 7.3.2 (run, listed there
   as a known issue); earlier releases were not checked.
-  [fix] Rolling-window indices such as ``RX5day`` no longer fail when a Dask
   time chunk is shorter than the rolling window: only the chunks that are too
   short are merged, other chunk layouts are kept (issue #526, PR #565).
   Confirmed failing with xarray 2026.2.0 and dask 2026.1.2 (run); it did not
   reproduce with xarray 2026.9.0 and dask 2026.8.0, so the affected releases
   are not determined.
-  [doc] Add the behaviour-change, ambiguity and change-detector rules to the
   release process (PR #563).

*****
7.3.2
*****

date: 2026-11-03


-  [fix] Honour every percentile requested from generic ``percentile`` while
   preserving the 7.3.1 single-percentile output shape (issue #557). From at
   least 7.2.0 through 7.3.1, the source used only the first requested value
   (7.2.0 source read).
-  [fix] Average the ECA&D leave-one-year-out bootstrap index estimates for
   temperature percentile counts TG10p/TG90p, TN10p/TN90p, and TX10p/TX90p
   (issue #540, PR #545). This is a
   7.3.0 regression: running 7.2.0 gives the correct ATBD value, while 7.3.0
   and 7.3.1 are affected.
-  [fix] Restrict the precipitation operand of ``CD`` and ``WD`` to wet days
   (RR >= 1 mm) (issue #541, PR #546). Affected in 7.2.0 and 7.3.1 (run).
-  [fix] Apply the requested percentile base period, interpolation,
   day-of-year window and ``only_leap_years`` setting to the default compound
   thresholds used by ``CD``, ``CW``, ``WD`` and ``WW`` (issue #560,
   PR #546). Affected in 7.2.0 and 7.3.1 (run).
-  [fix] Use the strict ECA&D ``TG > 5 degC`` GSL onset and honor disabled
   completeness for isolated missing values (issues #537 and #538, PR #548).
   Affected since at least 7.2.0 through 7.3.1; the 7.2.0 source was read, not
   run.
-  [fix] Accept CF precipitation-flux units in ``RX5day`` (issue #544,
   PR #549). Verified by running 7.3.1; the 7.2.0 source was read, but no
   earlier range is claimed.
-  [known issue] ``CD``, ``WD`` and ``WW`` can differ by one day at the edges
   of a subset percentile base period because the five-day calendar window is
   truncated instead of wrapped (issue #559).

*****
7.3.1
*****

date: 2026-11-02


-  [fix] Restrict ``only_leap_years`` percentile bootstrap calculations to the
   percentile base period (PR #514).
-  [fix] Correct the 7.3.0 ``date_event`` extrema regression that returned the
   period sum instead of the requested maximum or minimum. Chunked inputs no
   longer fail, and rolling extrema now return event dates (PR #517).
-  [fix] Non-monthly percent results have been wrong since at least 6.2.0
   (verified in 6.2.0, 7.0.0, and 7.2.0):
   ``count_occurrences(out_unit="%")`` returned fractions or raw counts instead
   of percentages, making common results 100 times too small (issue #520,
   PR #527).
-  [fix] Use the year containing February for the ``ONDJFM`` percentage
   denominator. Since at least 7.0.0, leap status was taken from the output
   timestamp year (verified in the 7.0.0 and 7.2.0 source; issue #521,
   PR #530).
-  [fix] Prevent annual percentage output from crashing across multiple years
   on fixed CF calendars (issue #522, PR #531), and use a 360-day denominator
   for ``360_day`` years. Since at least 7.0.0, annual denominators were
   hard-coded to 365 or 366 days (verified in the 7.0.0 and 7.2.0 source;
   issue #523, PR #531).
-  [fix] Report missing event dates when a consecutive-run period contains no
   event (issue #524, PR #529).
-  [fix] Include values equal to the 1 mm wet-day floor in
   ``R75pTOT``, ``R95pTOT``, ``R99pTOT``, and ``fraction_of_total``
   calculations. Since at least 7.0.0, the floor used the percentile
   threshold's strict ``>`` operator (verified in the 7.0.0 and 7.2.0 source;
   issue #525, PR #528).
-  [test] Record non-bootstrap performance invariants (PR #515).

*****
7.3.0
*****

date: 2026-10-30


-  [change] Use the ECA&D ATBD section 5.1 minimum valid-day rules by default,
   resolving the threshold automatically from annual, half-yearly, seasonal, or
   monthly output frequency.
-  [enh] Add ``completeness`` with explicit ``"ecad"``, ``"wmo"``,
   ``"strict"``, and ``"none"`` profiles or an inclusive configurable minimum
   valid fraction. The WMO profile distinguishes means and counts, sums, simple
   extrema, and conservatively unclassified operations.
-  [compat] Keep explicitly supplied ``allow_missing_periods`` values as a 7.2
   compatibility bridge. Spatially varying seasons and output period types not
   defined by ECA&D retain strict completeness.
-  [meta] Record the resolved period class, reference, policy version, execution
   options, aggregation class, and configured fraction in output provenance.
-  [doc] Add a migration guide for workflows created before 7.2, including the
   explicit setting needed to preserve calculate-from-available behavior.
-  [perf] Keep WMO completeness lazy and document its additional compute cost.
   The five-consecutive-missing-day rule runs only when the WMO profile is
   explicitly selected; the default ECA&D path does not pay that cost.
-  [fix] Keep built-in seasonal WMO checks limited to their selected months and
   preserve ``allow_partial_seasons`` behavior at cross-year boundaries.
-  [fix] Keep custom date-bounded seasons on strict completeness instead of
   applying calendar-month WMO thresholds.
-  [fix] Correct ``AMJJAS`` to include September, consistently with its documented
   April-to-September half-year definition.
-  [meta] Label absolute-temperature outputs as ``temperature: on_scale`` and
   temperature ranges and standard deviations as ``temperature: difference``.
   Reject physically incompatible metadata inference for dimensionless variables,
   such as a variable named ``RH`` whose declared unit is ``mm``.
-  [perf] Extend exact percentile-bootstrap execution to aggregate and compound
   spell indices, including aligned multivariable ``cftime`` inputs, while keeping
   safe reference fallbacks for unsupported or unaligned workloads.
-  [fix] Expose ``allow_missing_periods`` consistently from the generated ECA&D,
   DCSC and generic convenience functions.
-  [doc] Add a station-workflow performance guide covering vectorized station
   dimensions, memory-bounded batches, grouped index output and correct timing
   of lazy calculations.
-  [security] Refresh the development and documentation lockfile to patched
   ``certifi``, ``filelock``, ``nbconvert``, ``tornado`` and ``virtualenv``
   releases.

*****
7.2.1
*****

date: 2026-09-30


-  [fix] Keep completeness masking lazy for dask-backed inputs. The optional
   missing-period diagnostic no longer executes the dask graph before returning
   the result.
-  [fix] Distinguish intentionally out-of-season cells from missing observations
   when applying strict completeness checks to spatially varying seasons.
-  [enh] Record the resolved completeness policy, implementation method and
   options in output variable metadata in preparation for configurable ECA&D
   and WMO policies in icclim 7.3.

*****
7.2.0
*****

date: 2026-09-25


-  [change] **Behavioral change**: icclim now masks output periods to ``NaN``
   by default when the source time series is incomplete for that period. Previously,
   yearly or monthly indices could be computed from available timesteps only, even
   when some source timesteps were missing.
-  [enh] Add ``allow_missing_periods=True`` to preserve the previous behavior and
   compute incomplete periods from available timesteps.
-  [enh] Add ``allow_partial_final_period=True`` to compute only the final
   incomplete output period, useful for ongoing months or years, while keeping
   older incomplete periods masked.
-  [enh] Regenerate the public index-specific API wrappers so the new
   missing-period options are available on individual index functions.

******
7.1.11
******

date: 2026-09-18


-  [enh] Add JSON provenance sidecars for file outputs, including input fingerprints, index definitions, execution context and reproducibility metadata.
-  [fix] Restore the MAINT API after the provenance integration and keep provenance collection resilient when optional Git or runtime metadata is unavailable.
-  [doc] Stabilize Read the Docs builds by installing Git LFS through the build image, fetching LFS assets before Sphinx runs and avoiding execution of data-dependent tutorial notebooks.
-  [maint] Refresh generated API and coverage documentation, project logos, pre-commit hooks and documentation dependency locks.

*******
7.1.10
*******

date: 2026-08-23


-  [fix] Pin workflow-installed ``flit`` and ``flit_core`` to the same ``3.12.0`` release so PyPI publish jobs build with a compatible toolchain and avoid the failed ``v7.1.9`` release path.
-  [enh] Restore the optimized exact bootstrap route for ``cftime`` day-of-year percentile count indices after integrating the compiled order-stat count path into the public routing.
-  [fix] Preserve exact leap-year behavior for non-reference ``cftime`` study years by reusing the prepared 366-day nominal threshold field where needed.
-  [doc] Add real-data Kraken validation and exact-count redesign archive notes for the ``cftime`` bootstrap workflow.

******
7.1.9
******

date: 2026-08-23


-  [fix] Pin workflow-installed ``flit`` to a 3.x release so PyPI publish jobs do not emit the unsupported ``Import-Name`` metadata field.
-  [enh] Restore the optimized exact bootstrap route for ``cftime`` day-of-year percentile count indices after integrating the compiled order-stat count path into the public routing.
-  [fix] Preserve exact leap-year behavior for non-reference ``cftime`` study years by reusing the prepared 366-day nominal threshold field where needed.
-  [doc] Add real-data Kraken validation and exact-count redesign archive notes for the ``cftime`` bootstrap workflow.

******
7.1.8
******

date: 2026-08-23


-  [enh] Restore the optimized exact bootstrap route for ``cftime`` day-of-year percentile count indices after integrating the compiled order-stat count path into the public routing.
-  [fix] Preserve exact leap-year behavior for non-reference ``cftime`` study years by reusing the prepared 366-day nominal threshold field where needed.
-  [doc] Add real-data Kraken validation and exact-count redesign archive notes for the ``cftime`` bootstrap workflow.

******
7.1.7
******

date: 2026-07-29


-  [perf] Defer percentile-threshold materialization until a bootstrap path actually needs the threshold field, reducing setup overhead for dask-backed day-of-year percentile count indices.
-  [fix] Keep percentile bootstrap cases using ``threshold_min_value`` on the exact safe tiled path after Kraken validation showed the experimental fast path was not field-identical on real precipitation data.
-  [fix] Keep ``cftime`` percentile bootstrap cases on the exact safe tiled path after Kraken validation found a remaining one-cell mismatch in the experimental fast path.
-  [doc] Add maintainer notes for bootstrap architecture, readable implementation boundaries and the validated fast-path support matrix.

******
7.1.6
******

date: 2026-07-22


-  [enh] Extend the compiled percentile bootstrap count path to anchored annual seasonal outputs such as ``JJA`` and ``ONDJFM``.
-  [fix] Support the latest ``xclim`` missing-value method API during seasonal post-processing.
-  [doc] Add seasonal bootstrap validation results showing exact agreement against eager references on Kraken.

******
7.1.5
******

date: 2026-07-22


-  [enh] Extend the compiled percentile bootstrap count path to monthly outputs, so day-of-year percentile count indices such as ``TG90p``, ``TX90p`` and ``TN90p`` can avoid multi-million-task dask graphs for both annual and monthly frequencies.
-  [perf] Reuse each yearly bootstrap threshold across all output groups in the same year and avoid materializing nominal percentile thresholds, preserving the fast annual performance validated in ``v7.1.4``.
-  [doc] Document the percentile bootstrap strategy, supported cases, validation rules and Kraken benchmark results for future maintainers.

******
7.1.4
******

date: 2026-07-22


-  [enh] Speed up annual percentile bootstrap counts with a compiled rank-select path for day-of-year percentile count indices such as ``TG90p``, ``TX90p`` and ``TN90p``. Unsupported cases keep using the existing safe tiled bootstrap path.
-  [enh] Add separate memory-based tiling controls for the compiled bootstrap path, while preserving the reliable xclim-based fallback and ``ICCLIM_BOOTSTRAP_MODE=safe`` escape hatch.
-  [fix] Prepare temperature percentile thresholds from the full Celsius-normalized input series, so Kelvin input and explicitly Celsius input follow the same scientific path and produce identical saved thresholds.
-  [maint] Update generated API documentation after the bootstrap reliability changes.

******
7.1.3
******

date: 2026-07-20


Details
=======

-  [fix] Restore compatibility with latest ``xclim`` releases by adapting ``to_agg_units`` calls to the installed API signature instead of always passing ``deffreq``.
-  [enh] Add bootstrap reliability controls for day-of-year percentile thresholds. For dask-backed percentile count indices, icclim now uses a memory-budgeted tiled bootstrap path by default to avoid oversized dask graphs and reduce peak memory risk. ``bootstrap=False`` remains an explicit user shortcut for fast exploratory assessment only, because it disables the overlap correction and can bias percentile-based results.
-  [maint] Keep the existing bootstrap implementation as the release path while follow-up work continues on a native replacement. The experimental prepared-state optimization is not included in ``v7.1.3``.
-  [maint] Bump ``peter-evans/create-pull-request`` from ``v7`` to ``v8`` in CI maintenance workflows to avoid GitHub Actions Node 20 deprecation warnings.

******
7.1.2
******

date: 2026-07-20


Details
=======

-  [fix] Fix inflated seasonal totals in ``icclim.sum(...)`` when converting filtered daily rate data such as precipitation in ``mm/day`` to amounts. Seasonal selections like ``MAM`` no longer integrate across inter-season gaps, so reproduced cases such as ``4228.6`` now correctly return ``310.4``.
-  [enh] Add a faster daily-source conversion path for seasonal rate-to-amount handling, preserving the bug fix without paying the full cost of rebuilding sparse seasonal timelines.
-  [enh] Add generalized reference-verification scripts and regression tests covering seasonal precipitation and non-precipitation cases, plus a developer protocol for broader Climpact/manual comparisons.
-  [fix] Tighten reference-verification summaries so mismatched period coordinates raise an error instead of being compared positionally.

******
7.1.1
******

date: 2026-06-22


Details
=======

-  [maint] Publish release metadata for ``v7.1.1``. The seasonal rate-conversion fix and its associated verification tooling ship in ``v7.1.2``.

******
7.1.0
******

date: 2026-03-17


Details
=======

-  [maint] Use pull requests for automated maintenance tasks (coverage, API, logos) in CI to support protected ``master`` branch.

-  [fix] Standardize degree Celsius representation to ``degC`` throughout core threshold logic to resolve metadata inconsistencies and assertion errors in tests.
-  [fix] Resolve critical ``UnboundLocalError`` and ``TypeError`` regressions in ``threshold/factory.py``.
-  [maint] Improve code quality and type safety by resolving dozens of Ruff lints in 21 core files.
-  [maint] Refactor core modules for **Ruff compliance** (PLR0915, PLR2004, ARG, PD, N), improve modularity in ``icclim.main.index``, and ensure backward compatibility for ``ignore_Feb29th`` parameter (#186).
-  [maint] Improve **CI robustness** by restricting automated commits (coverage, API, logos) to the ``master`` branch, preventing recurring merge conflicts in PRs.
-  [maint] Expand Ruff ``per-file-ignores`` to white-list conventional patterns (magic numbers, prints) in notebooks, tests, and utility scripts.
-  [fix] Increase viewBox width of SVG logos to prevent version text cropping (#269).
-  [maint] Integrate and update external notebooks from C3S and C4I, fixing path handling issues and updating to latest API (#354).
-  [enh] Add GitHub Action to automatically synchronize tutorials to external GitLab/GitHub repositories.
-  [doc] Update tutorials index and add icclim version compatibility notes to all notebooks.

-  [fix] Add automatic rate-to-amount conversion for snow depth indices (``SND``)
   to resolve ``DimensionalityError`` when input units are in ``mm/s`` (#320).
-  [maint] Drop support for **Python 3.9** and require **Python 3.10+**.
-  [maint] Update development status in ``pyproject.toml`` to **Production/Stable**.
-  [enh] Implement **lazy loading** for ``xclim`` imports to improve startup time.
-  [fix] Fix bootstrapping logic in ``percentile.py`` and resolve regressions in generated API.
-  [fix] Move ``time_bounds`` to coordinates in the resulting Dataset to avoid
   errors when calling ``.sum()`` on the entire Dataset (#340).
-  [enh] Add ``run_index`` parameter to RLE-based indices to allow specifying RLE indexing behavior (e.g., "first" vs "last") (#321).
-  [fix] Fix ``sum_of_spell_lengths`` (used by ``WSDI`` and ``CSDI``) to correctly sum all spells instead of only returning the maximum spell length.
-  [fix] Fix date calculation (``event_date_start``, ``event_date_end``) when using ``run_index="last"``.
- [fix] Resolve UnboundLocalError during snow depth index calculation in certain configurations.
- [doc] Add conda-forge installation instructions to ``README.rst`` and ``installation.rst``.
-  [doc] Rewrite ``release_process.rst`` with up-to-date conda-forge bot behavior, rerender procedure and automerge instructions.
-  [maint] Add ``typing-extensions>=4.0`` to dependencies for Python 3.10/3.11 compatibility.
-  [maint] Add ``CI`` URL to ``pyproject.toml`` project URLs for PyPI badge display.
-  [enh] Add inline doctests to CI test suite and expand test coverage for generic reducers (#109).
-  [doc] Remove deprecated ``create_optimized_zarr_store`` from API documentation (#138).
-  [enh] Add support for spatially varying seasons in all indices by allowing
   ``slice_mode`` to accept a tuple of ``DataArray`` objects representing
   day-of-year bounds (#170).
-  [enh] Add ``allow_partial_seasons`` parameter to ``icclim.index`` to include
   incomplete seasons at the beginning or end of a time series. It supports
   granular control: ``True`` (both), ``False`` (none), ``"start"`` (first only),
   or ``"end"`` (last only) (#350).
-  [fix] Suppress ``UserWarning`` from ``xclim`` regarding frequency inference by explicitly setting the ``freq`` attribute on time coordinates and using a warning filter during aggregation.
-  [change] **Behavioral change**: Temperature variables recognized via ``standard_name`` (e.g., ``air_temperature``) are now automatically converted to ``degree_Celsius`` before computation when units differ. This ensures correct ECA&D index computation regardless of the input unit (e.g., Kelvin). Users who previously managed unit conversion manually may see different output values if ``out_unit`` was not explicitly set.
-  [fix] Fix ``RuntimeError: cannot cache function '_keetch_byram_drought_index'`` that occurred on ``import icclim`` in conda environments where xclim is installed from a compiled package. The fix defers access to ``xclim.atmos`` attributes in ``ecad/binding.py`` from class definition time to first use via lazy ``@property`` definitions.

******
7.0.5
******

date: 2026-03-03

Details
=======

-  [maint] Relax dependency constraints in ``pyproject.toml`` (e.g., ``numpy>=1.21``,
   ``xarray>=2022.6.0``, ``xclim>=0.45.0``) while maintaining support for
   bleeding-edge versions (Zarr 3.x, Pandas 3.x, Xarray 2026.x).
-  [maint] Standardize all CI/CD workflows (``ci.yml``, ``publish-to-pipy.yml``) and
   pre-commit hooks on **Python 3.11**.
-  [maint] Drop support for **Python 3.9** and require **Python 3.10+**.
-  [maint] Update ``publish-to-pipy.yml`` to support PyPI trusted publishing.
-  [maint] Bump pre-commit hooks: ``ruff`` to ``v0.15.2+`` and ``toml-sort`` to
   ``v0.24.3``.
-  [maint] Refine API extraction tool (``extract_icclim_funs.py``) to handle circular
   imports and guarantee 100% Ruff compliance in all generated code.
-  [maint] Project-wide linting and formatting of core modules, tests, and tutorials.
-  [maint] Release 7.0.5.

******
 7.0.4
******

date: 2025-10-06

Details
=======

-  [maint] Adjust some pinned dependencies (numpy)
-  [maint] pypi bumped to 7.0.4

******
 7.0.3
******

date: 2025-09-25

Details
=======

-  [maint] pypi bump to 7.0.3

******
 7.0.2
******

date: 2025-09-24

Details
=======

-  [maint] Bumped all dependency packages according to latest xclim.
   Fixed the code to deal with breaking changes in xarray, pint, xclim.

******
 7.0.0
******

date: 2024-04-30

Breaking changes summary
========================

- New package architecture.
- New toolchain with flit and ruff.
- ``clt`` standard variable uint changed.
- ``clone`` method added to Indicators.

Details
=======

-  [maint] **BREAKING CHANGE**
   Created a `_core` package which should not be used outside icclim source.
   Its content may change without deprecation warnings.

-  [enh] Added DCSC indices under `icclim.dcsc` namespace.

-  [doc] Adapt Christian's notebooks from ISENES and add them as
   tutorials in our documentation.

-  [doc] Add nbshpinx extension to render jupyter notebooks in
   the online documentation.

-  [maint] Migrate from [black, blackdoc, flake8, isort, pyupgrade,
   pydocstyle] to ruff

-  [maint] Migrate from setup.py to pyproject.toml

-  [maint] Make readthedocs build fail when there are warnings

-  [maint] Fix warnings in doc build

-  [maint] **BREAKING CHANGE**
   Update architecture to have a `src/` and a `tests/` directory at root level

-  [maint] **BREAKING CHANGE**
   Migrate build toolchain from setuptools to flit

-  [maint] Remove version number from `constants` module as it was
   causing the build process to import icclim. The version number is now
   statically set in src/icclim/__init__.py

-  [fix] Force xarray to read dataset sequentially to avoid a netcdf-c
   threading issue causing seg faults.

-  [enh] Add `publish-to-pypi.yml` github action to automatically build
   and publish icclim to pypi. This action is triggered by a github
   release being published. This action requires a manual approval on
   github.

- [enh] Add the following ECAD indices: PP (average of pressure),
  SS (sum of sunshine) and RH (average of humidity).

- [fix] **BREAKING CHANGE**
  the default unit of ``clt`` standard variable is now % as expected
  (was a wind strenght unit).

- [maint] **BREAKING CHANGE**
  Rework architecture to have a ``_core`` **private** package
  containing the core logic of icclim. Idea taken from numpy 2.0.

- [doc] Add docstring to almost all functions, classes and modules.
  This has been done to improve the generated documentation.
  co-authored: Github's copilot.

- [maint] Add missing type hints.

- [doc] Make use of readthedocs' autoapi library to generate the API
  documentation.

- [maint] Improve maintainability of ``tools/extract-icclim-funs.py`` to
  ease adding new registries (still not perfect).

- [fix] **BREAKING CHANGE**
  Add ``clone`` method to Indicators to avoid modifying the original instance
  when setting templating metadata.


*******
 6.5.0
*******

date: 2023-12

-  [maint] Adapt generic indicators "excess" and "deficit" to xclim
   0.45.
-  [maint] Upgrade minimal python version to 3.9
-  [fix] Avoid resampling SPI* indices.

*******
 6.4.0
*******

date: 2023-05

-  [maint] Upgrade to xclim 0.43 (released on 09/05/2023).
-  [maint] Change how xclim is pinned to allow patch changes.

*******
 6.3.0
*******


date: 2023-04

-  [maint] Upgrade to xclim 0.42 (released on 04/04/2023).

-  [fix] **BREAKING CHANGE**
   The indicators based on the difference
   between two variables (ecad: DTR, ETR, vDTR and anomaly) gave wrong
   values due to a bad unit conversion of the output. This was for
   example the case when the input variables are in Kelvin, the
   difference between the two variables is still in Kelvin but it cannot
   be converted to degree Celsius with the ususal `+273.15`. To
   workaround this issue, we first convert inputs to the expected output
   unit and then we compute the index.

-  [fix] **BREAKING CHANGE**
   Indices based on both a percentile
   threshold and a `threshold_min_value` (for ecad: r75p, r75pTOT, r95p,
   r95pTOT, r99p, r99pTOT) are now computing the exceedance rate on
   values above `threshold_min_value` as well. Previously this
   `threshold_min_value` was used to compute the percentile and the
   total (for rxxpTOT indices) but not the exceedance rate.

*******
 6.2.0
*******

date: 2023-02

-  [maint] Upgrade and adapt to xclim 0.40. Moved PercentileDataArray
   from xclim to icclim. Adapted the unit cenversion to use the hydro
   context.

-  [fix] Pin xclim to exact 0.40 to avoid breaking changes.

*******
 6.1.5
*******

date: 2022-11

-  [fix] Bug fix: not assuming longitude and latitude are lon and lat
   with respect to output metadata. Fix needed to work on E-OBS and
   other datasets.

*******
 6.1.3
*******

date: 2022-11

-  [fix] Bug fix for TNx.

*******
 6.1.2
*******

date: 2022-11

-  [fix] Add missing file to properly identify user_indices as a
   package.

*******
 6.1.0
*******

date: ?

-  [fix] Add unit getter/setter for BoundedThreshold.

-  [enh] Add ECAD wind indices ``{fxx, fg6bft, fgcalm, fg, ddnorth,
   ddeast, ddsouth, ddwest}``. `ddnorth` and `ddsouth` do not follow the
   ECAD's ATBD v11 requirements as their definition seems to be wrong in
   the document.

-  [enh] Add generic indicators as stand-alone functions in `icclim`
   namespace.

-  [doc] Add documentation for generic indicators stand-alone functions.

-  [doc] Add a recipe "how to" documentation for generic indicators.

-  [enh] Add ECAD's indices GSL, SPI3, SPI6 by binding them to xclim's
   indicators.

-  [maint] Upgrade to xclim 0.39.0

*******
 6.0.0
*******


date: 2022-10

-  [enh] Add generic indices

-  [enh] Make in_files.var.threshold and threshold parameters work with
   string values (a value with a unit or a percentile stamp)

-  [maint] **BREAKING CHANGE**
   ECAD indices are no longer configurable!
   Use generic indices instead.

-  [fix] **BREAKING CHANGE**
   ECAD indices CW, CD, WW, WD were computing
   the precipitation percentiles on day of year values where it should
   have been percentiles of the whole period (excluding dry days). This
   has been fixed.

-  [maint] icclim no longer carries a version of the clix-meta yml file.
   Previously it was used to generate the doc string and a few metadata
   of ECAD indices. It's no longer needed as we have put these metadata
   within StandardIndex declaration.

-  [maint] **BREAKING CHANGE**
   Removed the `clipped_season` option from
   `slice_mode`. With generic indices, `season` can be used with every
   indices. In particular, spell based indices (e.g. wsdi, cdd) are
   mapped to `max_consecutive_occurrence` or `sum_of_spell_lengths`
   generic indicators. Both compute the spell length before doing the
   resampling operation. So a spell that start and end outside the
   output frequency interval is properly accounted for its whole
   duration. That's for example the case of `slice_mode="month"`, a
   spell that would start in january and end in March, would be
   accounted in january results. However, when `slice_mode` is set to a
   season, where time is clipped and thus where xclim `select_time` is
   called, the behavior is similar to the former `clipped_season`, we
   first clip the time to the expected season, then we compute the
   index. Thus, events of spells that are before the season bound will
   be ignored in the results.

-  [maint] **BREAKING CHANGE**
   User index `max_nb_consecutive_events` is
   also mapped to `max_consecutive_occurrence`, consequently spells are
   also counted for their whole duration.

-  [enh] Make it possible to pass a simple dictionary in `in_files`,
   merging together basic `in_files` and `var_name` features. It looks
   like `in_files={"tasmax": "tasmax.nc", "tasmin": "tasmin.zarr"}`

-  [enh] Add `min_spell_length` parameter to index API in order to
   control the minimum duration of spells in `sum_of_spell_lengths`.

-  [enh] Add `rolling_window_width` parameter to index API in order to
   control the width of the rolling window in
   `max|min_of_rolling_sum|average`.

-  [enh] Add `doy_window_width` parameter to index API in order to
   control the width of aggregation windows when computing doy
   percentiles.

-  [maint] Deprecate `window_width` parameter. When filled, it is mapped
   to it is still mapped to `doy_window_width`.

-  [maint] Upgrade to xclim 0.38 and to xarray 2022.6.

-  [maint] Add BlackDoc to C.I (github actions) to keep or doc code
   example clean.

-  [enh] Add ECAD's RR index. It computes the sum of precipitations over
   days.

-  [enh] Add icclim logo and auto-update its inner version number.

-  [maint] Enable git lfs (large file storage) for `.svg` files to
   minimise the impact on storage of logo updates.

-  [enh] Improve icclim.indices to enable multi indices computation
   based on variable names
   `icclim.indices(index_group='tasmax',in_files=data)`

-  [fix] **BREAKING CHANGE**
   ECAD snow indices now expect a snow (snd)
   variable instead of a precipitation one.

-  [enh] Add `build_threshold` function that acts as a factory to create
   different kind of Threshold.

-  [enh] Add BoundedThreshold class. It allows to compute multiple
   threshold for a single variable. This feature is necessary for
   indices such as ECAD's "DDnorth". Instances of BoundedThreshold are
   created with the `build_threshold` factory function, E.G.
   `build_threshold(">= -20 degree AND <= 20 degree ")`

-  [enh] Make it possible to compute multiple percentiles at once.

-  [maint] Update coverage computation. Now tests files are ignored when
   calculating the code coverage, thus it dropped a little (by 3%).

-  [enh] Convert input data that are recognized as a precipitation
   amount into precipitation rate. This is necessary to handle e-obs
   precipitation datasets.

*******
 5.4.0
*******

-  [fix] When giving input as a list of netcdf files, the coordinate
   values are now merged using the `override` strategy, thus the first
   file with a given dimension define this dimension for all the files.

-  [fix] Fix the output unit of some indices (from "°C" to
   "degree_Celsius")

-  [fix] Fixed issued where dataset having a time_bds variable could not
   be processed by chunking the DataArray(s) instead of the Dataset.

*******
 5.3.0
*******

-  [enh] Add icclim version to history in outputted metadata.

-  [maint] **BREAKING CHANGE**
   Pin minimal pandas version to 1.3 to have
   the fix for https://github.com/pandas-dev/pandas/issues/24539

-  [enh] ``slice_mode``: seasons can now be defined to be between two
   exact dates.

-  [enh] ``slice_mode`` type can now be tuple[str, list], it works
   similarly to the list in input of seasons but, it enforces a length
   of 2.

-  [enh] ``slice_mode``: Added `clipped_season` keyword which ignores
   events starting before the season bounds (original behavior of
   ``season``).

-  [maint] ``slice_mode``: Modified `season` keyword to take into
   account events (such as in CDD) starting before the season bounds.
   This should improve the scientific validity of these seasonal
   computations. Plus it is in accordance to xclim way of doing this.

-  [maint] Added dataclass ClimateIndex to ease the introduction of new
   indices not in the ECAD standard.

-  [maint] Made use the new typing syntax thanks to ``from __future__
   import annotations``.

-  [maint] Add docstring validation into flake8 checks.

-  [enh] Improve API for date related parameters ``{time_range,
   base_period_time_range, ref_time_range}`` They can still be filled
   with a datetime object but additionally various string format are now
   available. This comes with dateparser library.

-  [doc] Update callback doc as its outputted value is very inaccurate
   when dask is enable.

-  [enh] T(X/N/G)(10/90)p indices threshold is now configurable with
   `threshold` parameter. Example of use: `icclim.tx90p(in_files=data,
   threshold=[42, 99])`

-  [enh|maint] threshold, history and source metadata have been updated
   to better describe what happens during icclim process.

-  [fix/doc] The documentation of the generated API for T(X/N/G)(10/90)p
   indices now properly use thier ECAD definitions instead of those from
   ETCCDI.

-  [enh/doc] Add [WSDI, CSDI, rxxp, rxxpTOT, CW, CD, WW, WD] indices in
   yaml definition. Note: We no longer strictly follow the yaml given by
   clix-meta.

-  [fix] custom seasonal slice_mode was broken when it ended in
   december. It's now fixed and unit tested.

-  [enh] Make ``in_file`` accept a dictionary merging together
   ``var_name`` and ``in_file`` features.

-  [enh] ``in_file`` dictionary can now be used to pass percentiles
   thresholds. These thresholds will be used instead of computing them
   on relevant indices.

-  [maint/internal] Refactored IndexConfig and moved all the logic to
   input_parsing.

-  [fix] Add auto detection of variables [prAdjust, tasAdjust,
   tasmaxAdjust, tasminAdjust]

*******
 5.2.2
*******

[maint] Remove constraint on numpy version as numba is now working with
np 1.22.

*******
 5.2.1
*******

-  [maint] Made Frequency part of SliceMode union.

-  [fix] slice_mode seasonal samplings was giving wrong results for
   quite a few indices. This has been fixed and the performances should
   also be improved by the fix. However, now seasonal slice_mode does
   not allow to use xclim missing values mechanisms.

-  [fix] user_index ExtremeMode config was not properly parsed when a
   string was used.

-  [fix] user_index Anomaly operator was not properly using the
   `ref_time_range` to setup a reference period as it should.

-  [fix] user_index Sum and Mean operators were broken due to a previous
   refactoring and a lack of unit tests, it is now fixed and tested.

-  [maint] Changed how `rechunker` dependency is pinned to add
   flexibility. We want a version above '0.3' but not the '0.4'.

-  [maint] For the newly generate API, on `custom_index` function, the
   parameter `user_index` is now mandatory.

*******
 5.2.0
*******

-  [maint] Update release process.
-  [enh] Improve `create_optimized_zarr_store` to accept a chunking
   schema instead of a single dim.
-  [enh] Make use of `fsspec` to generalize the storages where
   `create_optimized_zarr_store` can create its zarr stores.
-  [enh] Make CSDI and WSDI threshold configurable using the `threshold`
   parameter of icclim.index.
-  [enh] Add a function in `icclim` namespace for each ECA&D index for
   convenience.
-  [doc] Improve documentation about chunking.
-  [fix] `create_optimized_zarr_store` would throw an error when
   creating the first temp store if the chunks were not unified.

*******
 5.1.0
*******

-  [maint] **BREAKING CHANGE**
   Parameter ``out_file`` of icclim.index
   default value is now ``None``. When None, ``icclim.index`` only
   returns a xarray.Dataset and does not write to a default netcdf file.

-  [enh] Add code coverage in CI. This writes a comment with the full
   report in the PR.

-  [enh] Add coverage and conda badges in Readme.

-  [tst] Add unit test for modules ``main``, ``dispatcher``,
   ``cf_calendar``.

-  [fix] Rework ``cf_calendar`` following unit test writing.

-  [tst] Add simple integration test for ``icclim.index`` using index
   "SU".

-  [maint] Remove old, unmaintained integration tests and auxiliary
   tools. See 9ac35c2f_ for details.

-  [maint] Upgrade to xclim 0.34.

-  [fix] WSDI and CSDI percentile were computed on the studied period
   instead of the reference period.

-  [maint] Internal refactoring ``icclim.main`` module to ease
   maintainability.

-  [doc] Add contribution guide.

-  [enh] Add API endpoint ``icclim.create_optimized_zarr_store``. It is
   a context manager wrapping `rechunker` in order to rechunk a dataset
   without any chunk a given `dim` dimension.

-  [fix] Add zarr dependency, needed to update zarr store metadata after
   rechunking.

-  [fix] Fix installation from sources. The import in setup.py to get
   ``__version__`` meant we needed to have the whole environment
   installed before the moment it is actually installed by ``setup.py``.

-  [enh] Add API endpoint ``icclim.indices``. This allows to compute
   multiple indices at once.

-  [maint] Pin `dask` to its versions before `2022.01.1`. This is
   necessary for rechunker 0.3.3 to work.

-  [maint] Update types to use modern python typing syntax.

-  [fix] CI was passing even when tests were in failure. This has been
   fixed.

.. _9ac35c2f: https://github.com/cerfacs-globc/icclim/commit/9ac35c2f7bda76b26427fd433a79f7b4334776e7

*******
 5.0.2
*******

-  [fix] Update extracting script for C3S. imports were broken.
-  [doc] Update release process doc.
-  [fix] Bug on windows breaking unit tests.
-  [fix] Bug on windows unable to get the timezone in our logger.
-  [fix] Pin to numpy 1.21 for now. Numba seems to dislike version 1.22
-  [fix] LICENCE was still not exactly following Apache guidelines.
   NOTICE has been removed.

*******
 5.0.1
*******

-  [fix] Modify LICENCE and NOTICE to follow Apache guidelines. LICENCE
   has also been renamed to english LICENSE.

*******
 5.0.0
*******

We fully rewrote icclim to benefit from Xclim, Xarray, Numpy and Dask. A
lot of effort has been to minimize the API changes. Thus for all scripts
using a former version of icclim updating to this new version should be
smooth.

We made a few improvements on the API
   -  We replaced everywhere the french singular word "indice" by the
      proper english "index". You should get a warning if you still use
      "indice" such as in "indice_name".

   -  When ``save_percentile`` is used, the resulting percentiles are
      saved within the same netcdf file as the climate index.

   -  Most of the keywords (such as slice_mode, index_name, are now case
      insensitive to avoid unnecessary errors.

   -  When ``in_files`` is a list the netcdf are combined to lookup them
      all the necessary variables.

   -  When multiple variables are stored into a single ``in_files``,
      there is no more need to use a list.

   -  ``in_files`` parameter can now be a Xarray.Dataset directly. In
      that case, ``out_file`` is ignored.

   -  ``var_name`` parameter is now optional for ECA&D indices, icclim
      will try to look for a valid variable depending on the index
      wanted

   -  ``transfer_limit_Mbytes`` parameter is now used to adjust how Dask
      should chunk the dataset.

   -  The output of ``icclim.index()`` is now the resulting Xarray
      Dataset of the index computation. ``out_file`` can still be used
      to write output to a netcdf.

   -  `logs_verbosity` parameter can now control how much logs icclim
      will produce. The possible values are ``{"HIGH", "LOW",
      "SILENT"}``.

Additionally
   -  icclim C code has also been removed. This makes the installation
      and maintenance much easier.
   -  Climate indices metadata has been enriched with Xclim metadata.
   -  With this rewrite a few indices were fixed as they were giving
      improper results.
   -  Performances have been significantly improved, especially thanks
      to Dask.

Breaking changes
================

Some utility features of icclim has been removed in 5.0.0. This include
`util.regrid` module as well as `util.spatial_stat` module. For
regridding, users are encouraged to try `xESMF
<https://pangeo-xesmf.readthedocs.io/en/latest>`_ or to use xarray
selection directly. For spatial stats, Xarray provides a
`DataArrayWeighted
<https://xarray.pydata.org/en/stable/generated/xarray.DataArray.weighted.html>`_

.. note::

   It is highly recommended to use Dask (eventually with the distributed
   scheduler) to fully benefit from the performance improvements of
   version 5.0.0.

Release candidates for 5.0 change logs
======================================

-  [fix] Make HD17 expect tas instead of tas_min.
-  [fix] Fix performance issue with indices computed on consecutive days
   such as CDD.
-  [maint] Add Github action CI to run unit tests.
-  [maint] Add pre-commit CI to fix lint issues on PRs.
-  [maint] Update sphinx and remove old static files.
-  [doc] Restructure documentation to follow diataxis principles.
-  [doc] Add some articles to documentation.
-  [maint] Drop support for python 3.7
-  [maint] Add github templates for issues and pull requests.
-  [maint] Simplify ecad functions output to a single DataArray in most
   cases.
-  [fix] Fix lint for doc conf.
-  [fix] Add all requirements to requirements_dev.txt
-  [doc] Update Readme from md to rst format. Also changed content.
-  [doc] Add a dev documentation article "how to release".
-  [doc] Add a dev documentation article "continuous integration".
-  [doc] Update installation tutorial.
-  [doc] Various improvements in doc wording and display.
-  [doc] Start to documente ECA&D indices functions.
-  [doc] Add article to distinguish icclim from xclim.
-  [maint] Refactored ecad_functions (removed duplicated code,
   simplified function signatures...)
-  [maint] Refactored IndexConfig to hide some technical knowledge which
   was leaked to other modules.
-  [enh] Made a basic integration of clix-meta yaml to populate the
   generated docstring for c3s.
-  [maint] This makes pyyaml a required dependency of icclim.
-  [fix] Fixed an issue with aliasing of "icclim" module and "icclim"
   package
-  [maint] Added some metadata to qualify the ecad_indices and recognize
   the arguments necessary to compute them.
-  [maint] Added readthedocs CI configuration. This is necessary to use
   python 3.8.
-  [enh] Added `tools/extract-icclim-funs.py` script to extract from
   icclim stand-alone function for each indices.
-  [enh] Added `icclim.indices` function (notice plural) to list the
   available indices.
