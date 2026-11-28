# unit_tests.R -- U01 to U24 (section 11). Each returns the number of violations.
# Uses the functions of lib.R; reads no file except where U18 is given the first boot cell.

near <- function(a, b, tol) !is.na(a) && !is.na(b) && abs(a - b) <= tol
isna <- function(a) is.na(a)

run_unit_tests <- function(boot_first_cell) {
  res <- list()
  add <- function(id, v) res[[length(res) + 1]] <<- list(id = id, v = v)

  # U01
  v <- 0
  xs <- c(0.5, 2.4, 2.5, -0.5, -1.5, 8.49, 8.5); ex <- c(1, 2, 3, 0, -1, 8, 9)
  for (i in seq_along(xs)) if (rnd(xs[i]) != ex[i]) v <- v + 1
  add("U01_round", v)

  # U02
  v <- 0
  v <- v + (hour_key("2020-01-01T00:00:00.000Z") != 438288)
  v <- v + (hour_key("2012-12-01T00:00:00.000Z") != 376200)
  v <- v + (hour_key("2019-12-31T23:00:00.000Z") != 438287)
  v <- v + (hour_key("2026-11-09T23:00:00.000Z") != 498407)
  v <- v + (hour_key("1970-01-01T00:00:00.000Z") != 0)
  add("U02_key", v)

  # U03
  v <- 0
  v <- v + (epoch_ms("2012-01-01 00:00") != 1325376000000)
  v <- v + (epoch_ms("1970-01-01 00:30") != 1800000)
  v <- v + (epoch_ms("2026-11-25T12:01:02.013Z") != 1795608062013)
  v <- v + (epoch_ms("2026-11-26 12:00") != 1795694400000)
  v <- v + (epoch_ms("2026-11-26 00:00") != 1795651200000)
  v <- v + (ms_to_text(1795694400000.0) != "2026-11-26T12:00:00.000Z")
  v <- v + (ms_to_text(1795608062013.4) != "2026-11-25T12:01:02.013Z")
  v <- v + (ms_to_text(0.0) != "1970-01-01T00:00:00.000Z")
  v <- v + (ms_to_text(1330473600000.0) != "2012-02-29T00:00:00.000Z")
  v <- v + (hour_key("2015-06-20 12:00") != 398556)
  add("U03_time", v)

  # U04
  v <- 0
  x <- as.numeric(1:2000)
  v <- v + !near(pct(x, 0.025), 50.975, 1e-9)
  v <- v + !near(pct(x, 0.975), 1950.025, 1e-9)
  x <- as.numeric(1:11)
  v <- v + !near(pct(x, 0.90), 10, 1e-9)
  v <- v + !near(pct(x, 0.99), 10.9, 1e-9)
  v <- v + !near(med(x), 6, 1e-9)
  v <- v + !near(med(c(1, 2, 3, 4)), 2.5, 1e-9)
  add("U04_percentile", v)

  # U05
  v <- 0
  v <- v + (mic("0.500000") != 500000)
  v <- v + (mic("-0.020000") != -20000)
  v <- v + (mic("10.000000") != 10000000)
  v <- v + (mic("-1.000000") != -1000000)
  v <- v + (fmtD(-0.0000001) != "0.000000")
  v <- v + (mic(fmtD(-0.0000001)) != 0)
  add("U05_mic", v)

  # U06
  v <- 0
  mp <- make_map(c(0, 3600000, 10800000), c(1000.0, 2000.0, 4000.0))
  v <- v + !near(Hread(mp, 2250000), 1250, 1e-9)
  v <- v + !near(Hread(mp, 1350000), 1000, 1e-9)
  v <- v + !near(Hread(mp, 3150000), 1500, 1e-9)
  v <- v + !near(Hread(mp, 1349999), 1000, 1e-9)
  v <- v + !near(Hread(mp, 5400000), 2000, 1e-9)
  v <- v + !near(Hread(mp, 8551000), 4000, 1e-9)
  v <- v + !isna(Hread(mp, 19350005))
  v <- v + !near(Hread(mp, 2250000.5), 1250.000138888889, 1e-9)
  v <- v + !(in_range(500.0) && !in_range(499.9) && in_range(500000.0) && !in_range(500000.1))
  add("U06_hourly_read", v)

  # U07
  v <- 0
  S <- list(r = c(0, 900000, 1800000, 6000000, 9600000), v = c(100.0, 200.0, 150.0, 300.0, 500.0))
  v <- v + !near(Eread(S, 450000), 150, 1e-9)
  v <- v + !near(Eread(S, 900000), 200, 1e-9)
  v <- v + !near(Eread(S, 1350000), 175, 1e-9)
  v <- v + !near(Eread(S, 0), 100, 1e-9)
  v <- v + !isna(Eread(S, -1))
  v <- v + !isna(Eread(S, 3000000))
  v <- v + !near(Eread(S, 1800000), 150, 1e-9)
  v <- v + !near(Eread(S, 6000000), 300, 1e-9)
  v <- v + !near(Eread(S, 7800000), 400, 1e-9)
  v <- v + !near(Eread(S, 9600000), 500, 1e-9)
  v <- v + !isna(Eread(S, 9600001))
  add("U07_event_read", v)

  # U08
  v <- 0
  v <- v + !near(clock_base(1000), 5.676885120152289, 1e-9)
  v <- v + !near(clock_base(1400), 5.676885120152289, 1e-9)
  v <- v + !near(clock_base(3000), 4.205951632159436, 1e-9)
  v <- v + !near(clock_base(5000), 3.440066128281308, 1e-9)
  v <- v + !near(clock_base(10000), 2.6188552085600927, 1e-9)
  v <- v + !near(clock_base(20000), 1.9936833617872496, 1e-9)
  v <- v + !near(clock_base(50000), 1.9936833617872496, 1e-9)
  v <- v + !near(clock_c(3000, "long"), 5.173320507556106, 1e-9)
  v <- v + !near(clock_c(3000, "short"), 1.2617854896478307, 1e-9)
  add("U08_clock", v)

  # U09
  v <- 0
  t <- 1590987600000; cc <- 4.2
  v <- v + !near(t + cc * 3600000.0, 1591002720000, 1e-3)
  v <- v + !near(lag_dr(cc), 12129230.769230772, 1e-6)
  v <- v + !near(lag_n(cc), 3821538.4615384615, 1e-6)
  cc <- 4.0
  v <- v + !near(lag_dr(cc), 11551648.351648353, 1e-6)
  v <- v + !near(lag_n(cc), 3639560.4395604394, 1e-6)
  add("U09_tau_lags", v)

  # U10
  v <- 0
  ks <- 0:10
  dm <- make_map(ks * 3600000.0, 100.0 + 20.0 * ks)
  tau <- 8 * 3600000.0 + 1350000.0; cc <- 4.0
  Fd <- Hread(dm, tau - lag_dr(cc)); Fn <- Hread(dm, tau - lag_n(cc))
  v <- v + !near(Fd, 195.82417582417582, 1e-9)
  v <- v + !near(Fn, 239.7802197802198, 1e-9)
  Ff <- function(x) Hread(dm, x)
  v <- v + !near(B_gen(Ff, Ff, tau, cc, "floor"), 195.82417582417582, 1e-9)
  v <- v + !near(B_gen(Ff, Ff, tau, cc, "central"), 435.6043956043956, 1e-9)
  v <- v + !near(B_gen(Ff, Ff, tau, cc, "ceiling"), 495.54945054945057, 1e-9)
  # the floor value does not read F(xN): remove the hours that xN needs
  xN <- tau - lag_n(cc)
  kN <- floor((xN - CENTER) / HOUR)
  dm2 <- dm; idx <- (kN - dm2$K0h + 1):(kN - dm2$K0h + 2); dm2$v[idx] <- NA_real_
  Ff2 <- function(x) Hread(dm2, x)
  v <- v + !isna(Hread(dm2, xN))
  v <- v + !near(B_gen(Ff, Ff2, tau, cc, "floor"), 195.82417582417582, 1e-9)
  add("U10_B", v)

  # U11
  v <- 0
  js <- setdiff(0:40, 20)
  lm <- make_map(js * 3600000.0, 1000.0 + 10.0 * js)
  v <- v + !near(m24_rec(lm, 30 * 3600000.0 + 1350000.0), 1070, 1e-9)
  v <- v + !near(m24_rec(lm, 30 * 3600000.0 + 1350000.0 - 1.0), 1060, 1e-9)
  v <- v + !near(m24_rec(lm, 30 * 3600000.0 + 1350000.0 + 0.9 * 3600000.0), 1070, 1e-9)
  em <- lm; em$v[] <- NA_real_
  v <- v + !isna(m24_rec(em, 30 * 3600000.0 + 1350000.0))
  v <- v + (floor_state(1070, 1070) != "ok")
  v <- v + (floor_state(1069.999, 1070) != "break")
  v <- v + (floor_state(1070, NA_real_) != "unknown")
  v <- v + (floor_state(0.0, 1070) != "impossible")
  v <- v + (floor_state(-5.0, 1070) != "impossible")
  v <- v + (floor_state(NA_real_, 1070) != "na")
  v <- v + !(1050 < 1070)
  v <- v + (1070 < 1070)
  add("U11_floor", v)

  # U12
  v <- 0
  v <- v + (err(850, 1000) != -15)
  v <- v + (err(1150, 1000) != 15)
  v <- v + (err(17, 20) != -15)
  v <- v + !near(err(1149, 1000), 14.9, 1e-9)
  v <- v + !(err(850, 1000) <= -15.0 && err(1150, 1000) >= 15.0)
  v <- v + (err(1149, 1000) >= 15.0 || err(1149, 1000) <= -15.0)
  add("U12_error", v)

  # U13
  v <- 0
  r <- cap_calc(2600, 100, 1500)
  v <- v + (r$shown != 1800) + (r$precap != 2500) + !r$capped
  r <- cap_calc(1900, 100, 1500)
  v <- v + r$capped
  r <- cap_calc(1901, 100, 1500)
  v <- v + !r$capped + (r$precap != 1801)
  r <- cap_calc(1700.5, 0, 1500)
  v <- v + (r$precap != 1701)
  add("U13_cap", v)

  # U14
  v <- 0
  cls <- function(a, b, s) class_hour(a, b, s)
  v <- v + (cls(-20, -16, "ok") != "stays_low")
  v <- v + (cls(-20, -15.0, "ok") != "stays_low")
  v <- v + (cls(-20, -14.9, "ok") != "explained")
  v <- v + (cls(-20, 0, "ok") != "explained")
  v <- v + (cls(-20, 14.9, "ok") != "explained")
  v <- v + (cls(-20, 14.9, "break") != "within_breaks_floor")
  v <- v + (cls(-20, 0, "unknown") != "within_breaks_floor")
  v <- v + (cls(-20, 15.0, "ok") != "turns_high")
  v <- v + (cls(-20, 15.0, "break") != "turns_high")
  v <- v + (cls(-15.0, -14.0, "ok") != "explained")
  v <- v + (cls(-14.9, 0, "ok") != "")
  v <- v + !(-15.0 < -14.9 && -14.9 < 15.0)
  v <- v + (cls(15.0, 0, "ok") != "") + (15.0 <= -15.0) + (-15.0 < 15.0 && 15.0 < 15.0)
  v <- v + !(-10 > -15.0 && -10 < 15.0 && 15.0 >= 15.0)
  v <- v + (14.9 >= 15.0)
  add("U14_classes", v)

  # U15
  v <- 0
  v <- v + (S_vol(c(100, 120, 110, 150, 90))$S != 80)
  v <- v + (S_vol(c(NA, 100, 130, NA, 90))$S != 30)
  v <- v + !enough_data(5, 5) + enough_data(4, 5)
  v <- v + !enough_data(9, 10) + enough_data(8, 10)
  v <- v + (60 > 100 - 40) + !(60.000001 > 100 - 40)
  v <- v + !((30 - 40) < 0.0)
  v <- v + !(10 >= 0.10 * 100) + (9.999 >= 0.10 * 100)
  v <- v + !(25 >= 0.25 * 100)
  add("U15_volume", v)

  # U16
  v <- 0
  dmap <- make_map((0:799) * 3600000.0, as.numeric(0:799))
  p1 <- p1_build(dmap)
  v <- v + !near(p1_get(p1, 799 * 3600000.0 + 1350000.0), 439.5, 1e-9)
  v <- v + !near(p1_get(p1, 799 * 3600000.0 + 1350000.0 + 1800000.0), 439.5, 1e-9)
  d2 <- dmap; d2$v[(80:439) + 1] <- NA_real_
  v <- v + !near(p1_get(p1_build(d2), 799 * 3600000.0 + 1350000.0), 619.5, 1e-9)
  d3 <- dmap; d3$v[(80:440) + 1] <- NA_real_
  v <- v + !isna(p1_get(p1_build(d3), 799 * 3600000.0 + 1350000.0))
  v <- v + !near(Hread(dmap, 500 * 3600000.0 + 1350000.0 - 336.0 * 3600000.0), 164.0, 1e-9)
  add("U16_placebo", v)

  # U17
  v <- 0
  Cm <- rbind(c(2, 1, 0), c(0, 0, 0))
  nd <- draw_num_den(Cm, c(4, -2, 7), c(2, 1, 3))
  v <- v + (nd$num[1] != 6) + (nd$den[1] != 5)
  v <- v + !near(nd$num[1] / nd$den[1], 1.2, 1e-12) + !near((100.0 * nd$num[1]) / nd$den[1], 120.0, 1e-9)
  v <- v + (nd$den[2] != 0)
  xl <- function(elf, efa) (if (efa <= -15.0) 1 else 0) - (if (elf <= -15.0) 1 else 0)
  v <- v + (xl(-20, -10) != -1) + (xl(-10, -20) != 1)
  add("U17_resample", v)

  # U18
  v <- 0
  v <- v + (boot_block(0, 85) != 0) + (boot_block(999999999999, 85) != 84)
  v <- v + (boot_block(0, 83) != 0) + (boot_block(999999999999, 83) != 82)
  v <- v + (boot_block(500000000000, 7) != 3)
  v <- v + (boot_first_cell != 343638232196)
  v <- v + (boot_block(boot_first_cell, 85) != 29) + (boot_block(boot_first_cell, 83) != 28)
  add("U18_boot_index", v)

  # U19
  v <- 0
  v <- v + (period_of("2019-12-31T23:00:00.000Z") != "design")
  v <- v + (period_of("2020-01-01T00:00:00.000Z") != "test")
  v <- v + (period_of("2012-11-30T23:00:00.000Z") != "burnin")
  v <- v + (period_of("2012-12-01T00:00:00.000Z") != "design")
  v <- v + (month_index("2012-12-01T00:00:00.000Z", "design") != 0)
  v <- v + (month_index("2019-12-31T23:00:00.000Z", "design") != 84)
  v <- v + (month_index("2020-01-01T00:00:00.000Z", "test") != 0)
  v <- v + (month_index("2026-11-09T23:00:00.000Z", "test") != 82)
  add("U19_periods", v)

  # U20
  v <- 0
  v <- v + !near(Ndead_fn(20, 10, 1, 3), 40, 1e-12)
  v <- v + !near(Ndead_fn(20, 10, 1, 0.5), 20, 1e-12)
  gv <- function(x) (sum(pmax(0.0, x - x[1]))) / 12.0
  v <- v + !near(gv(c(0, 6, 12, 6, 0)), 2.0, 1e-12)
  v <- v + !near(gv(c(0, 3, 6, 3, 0)), 1.0, 1e-12)
  v <- v + !near(1.0 / 2.0, 0.5, 1e-12)
  add("U20_dead", v)

  # U21
  v <- 0
  v <- v + (5 * 12 != 60) + (5 * 12 > 60) + (5 * 13 != 65) + !(5 * 13 > 60)
  v <- v + (w(100 < 100))
  r <- a5_class(Q = c(NA, 1, 1, 1, 1), TLF = c(100, 100, NA, 100, 100), B = c(0, 0, 0, 0, 0),
                tau = c(50, -1, 150, 101, 50), x0 = 0, xend = 100, P0 = 100)
  v <- v + (r$n_outside != 2) + (r$n_missing != 2) + (r$n_eval != 1) + (r$n_below != 0)
  add("U21_refute", v)

  # U22
  v <- 0
  r <- shares_net(10, 3, 10, 2, 8, 2)
  v <- v + !near(r$e, 30.0, 1e-12) + !near(r$p1, 20.0, 1e-12) + !near(r$p2, 25.0, 1e-12)
  v <- v + (fmtD(r$e) != "30.000000") + (fmtD(r$p1) != "20.000000") + (fmtD(r$p2) != "25.000000")
  v <- v + (fmtD(r$net) != "5.000000")
  r2 <- shares_net(10, 3, 10, 2, 0, 0)
  v <- v + !is.na(r2$net) + (fmtD(r2$net) != "")
  add("U22_shares", v)

  # U23
  v <- 0
  ws <- function(x) vapply(x, function(z) if (is.na(z)) "" else fmtD(z), "")
  lm_ <- function(f, c) label_main(ws(f), ws(c))$label
  v <- v + (lm_(c(30, 26, 25.000000), c(20, 30, 40)) != "large")
  v <- v + (lm_(c(30, 26, 24.999999), c(9.9, 9.0, -3)) != "small")
  v <- v + (lm_(c(30, 26, 24.999999), c(9.9, 10.000000, 5)) != "in between")
  v <- v + (lm_(c(30, 26, NA), c(5, 5, 5)) != "small")
  v <- v + (lm_(c(30, 26, NA), c(5, 5, NA)) != "undefined")
  v <- v + (lm_(c(30, 30, 30), c(5, 5, 5)) != "large")
  v <- v + !label_main(ws(c(30, 30, 30)), ws(c(5, 5, 5)))$both
  v <- v + (label_pair(ws(25.000000), ws(NA)) != "large")
  v <- v + (label_pair(ws(24.999999), ws(9.999999)) != "small")
  v <- v + (label_pair(ws(24.999999), ws(10.000000)) != "in between")
  v <- v + (label_pair(ws(NA), ws(NA)) != "undefined")
  v <- v + ((if ("a" != "b") 1 else 0) != 1) + ((if ("a" != "a") 1 else 0) != 0)
  add("U23_label", v)

  # U24
  v <- 0
  # C3: the two creek toy cases test the comparison alone (T_LF = 100 is outside the in-range condition)
  v <- v + !creek_cmp(5.0, 100.0) + creek_cmp(4.999, 100.0)
  # C2: 1.10 * 100.0 is 110.00000000000001 in doubles, so Tc = 110.0 is NOT falls rising
  v <- v + is_falls_rising(110.0, 100.0) + is_falls_rising(109.9, 100.0)
  v <- v + is_falls_rising(110.0, NA_real_)
  add("U24_creek_group", v)

  res
}
