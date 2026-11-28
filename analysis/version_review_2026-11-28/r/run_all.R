Sys.setlocale("LC_COLLATE", "C")
# Step replay analysis, R analyst. Run from analysis/version_review_2026-11-28/ :
#   Rscript --vanilla r/run_all.R
options(warn = 1, stringsAsFactors = FALSE)
OUT <- "r"
HOUR <- 3600000.0
CENTER <- 1350000.0
out_files <- c("table1_daily_stretch.csv", "table2_reading.csv", "table3_learning_path.csv",
               "table3_stretch_totals.csv", "table4_fidelity.csv", "table5_outage.csv",
               "checks.csv", "row_accounting.csv")
for (f in out_files) if (file.exists(file.path(OUT, f))) file.remove(file.path(OUT, f))
t_start <- Sys.time()

## ---------- basic helpers ----------
fmt6 <- function(x) {
  s <- sprintf("%.6f", x)
  s[s == "-0.000000"] <- "0.000000"
  s[is.na(x)] <- ""
  if (any(grepl("NA|NaN|Inf|e", s[!is.na(x)]))) stop("bad number format")
  s
}
fmtd <- function(x) { s <- sprintf("%d", x); s[is.na(x)] <- ""; s }
mic <- function(s) as.numeric(sub(".", "", s, fixed = TRUE))
seqsum <- function(x) { s <- 0.0; for (v in x) s <- s + v; s }
med_of <- function(x) {
  x <- sort(x); n <- length(x)
  if (n %% 2 == 1) x[(n - 1) / 2 + 1] else (x[n / 2] + x[n / 2 + 1]) / 2.0
}
pct_of <- function(x, p) {
  x <- sort(x); m <- length(x)
  pos <- (m - 1) * p; i <- floor(pos); frac <- pos - i
  if (i + 1 > m - 1) x[i + 1] else x[i + 1] + frac * (x[i + 2] - x[i + 1])
}
hourkey <- function(Y, M, D, H) {
  y <- Y - ifelse(M <= 2, 1, 0)
  era <- y %/% 400
  yoe <- y - era * 400
  doy <- (153 * (M + ifelse(M > 2, -3, 9)) + 2) %/% 5 + D - 1
  doe <- yoe * 365 + yoe %/% 4 - yoe %/% 100 + doy
  days <- era * 146097 + doe - 719468
  days * 24 + H
}
form_ok <- function(s) grepl("^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:00:00\\.000Z$", s)
key_of_predTs <- function(s) {
  ok <- form_ok(s)
  r <- rep(NA_real_, length(s))
  ss <- s[ok]
  r[ok] <- hourkey(as.numeric(substr(ss, 1, 4)), as.numeric(substr(ss, 6, 7)),
                   as.numeric(substr(ss, 9, 10)), as.numeric(substr(ss, 12, 13)))
  r
}
stretch_of <- function(d10) {
  ifelse(d10 < "2026-10-08", "", ifelse(d10 <= "2026-11-13", "1",
         ifelse(d10 <= "2026-11-26", "2", "3")))
}
## look-up of hourly values by hour key; NA outside the array
make_hv <- function(arr, K0h) {
  n <- length(arr)
  function(K) {
    idx <- K - K0h + 1
    ok <- !is.na(idx) & idx >= 1 & idx <= n
    r <- rep(NA_real_, length(K))
    r[ok] <- arr[idx[ok]]
    r
  }
}
truth_vec <- function(tau, hv) {
  lo0 <- floor((tau - CENTER) / HOUR) * HOUR
  cLo <- lo0 + CENTER
  cHi <- lo0 + HOUR + CENTER
  lo <- hv(lo0 / HOUR)
  hi <- hv(lo0 / HOUR + 1)
  haslo <- !is.na(lo); hashi <- !is.na(hi)
  v <- rep(NA_real_, length(tau))
  c1 <- haslo & hashi
  v[c1] <- lo[c1] + (hi[c1] - lo[c1]) * ((tau[c1] - cLo[c1]) / HOUR)
  c2 <- !c1 & haslo & ((tau - cLo) <= HOUR)
  v[c2] <- lo[c2]
  c3 <- !c1 & !c2 & hashi & ((cHi - tau) <= HOUR)
  v[c3] <- hi[c3]
  v
}
in_range <- function(v) !is.na(v) & v >= 500.0 & v <= 500000.0
label_of <- function(r, pass) {
  if (r == "") return("no conclusion (no data)")
  if (pass == 0) return("no conclusion (fidelity)")
  m <- mic(r)
  if (m < 500000) "step caused it" else if (m >= 800000) "step did not cause it" else "in between"
}

## ---------- checks bookkeeping ----------
checks <- list()
write_lines_file <- function(lines, path) {
  con <- file(path, "wb"); writeBin(charToRaw(paste0(paste(lines, collapse = "\n"), "\n")), con); close(con)
}
write_checks <- function() {
  lines <- c("id,description,expected,got,result",
             vapply(checks, function(x) paste(x$id, x$id, x$expected, x$got, x$result, sep = ","), ""))
  write_lines_file(lines, file.path(OUT, "checks.csv"))
}
add_check <- function(id, expected, got, info = FALSE) {
  expected <- as.character(expected); got <- as.character(got)
  res <- if (info) "I" else if (identical(expected, got)) "P" else "F"
  if (info) expected <- ""
  checks[[length(checks) + 1]] <<- list(id = id, expected = expected, got = got, result = res)
  if (res == "F") {
    write_checks()
    cat("STOP: check", id, "failed: expected", expected, "got", got, "\n")
    quit(save = "no", status = 1)
  }
}
add_count <- function(id, v) add_check(id, "0", sprintf("%d", as.numeric(v)))

## ---------- unit tests ----------
{
  v <- 0
  shown_of <- function(u, L) floor(min(u, 1.2 * L) + 0.5)
  capped_of <- function(u, L) u > (1.2 * L)
  if (capped_of(1200.0, 1000.0) || shown_of(1200.0, 1000.0) != 1200) v <- v + 1
  if (!capped_of(1300.0, 1000.0) || shown_of(1300.0, 1000.0) != 1200) v <- v + 1
  if (capped_of(1100.4, 1000.0) || shown_of(1100.4, 1000.0) != 1100) v <- v + 1
  add_count("U01_shown_cap", v)

  v <- 0
  xs <- c(1250, 750, 1000); ys <- c(1000, 1000, 800)
  ra <- (xs / ys) * 100.0; er <- ((xs - ys) / ys) * 100.0
  if (!identical(ra, c(125, 75, 125))) v <- v + 1
  if (!identical(er, c(25, -25, 25))) v <- v + 1
  if (fmt6(seqsum(ra) / 3) != "108.333333") v <- v + 1
  if (med_of(ra) != 125) v <- v + 1
  if (fmt6(seqsum(abs(er)) / 3) != "25.000000") v <- v + 1
  add_count("U02_error", v)

  v <- 0
  tests <- list(c("2026-09-30T23:00:00.000Z", ""), c("2026-10-07T23:00:00.000Z", ""),
                c("2026-10-08T00:00:00.000Z", "1"), c("2026-11-13T23:00:00.000Z", "1"),
                c("2026-11-14T00:00:00.000Z", "2"), c("2026-11-26T23:00:00.000Z", "2"),
                c("2026-11-27T00:00:00.000Z", "3"), c("2026-11-28T11:00:00.000Z", "3"))
  for (tt in tests) if (stretch_of(substr(tt[1], 1, 10)) != tt[2]) v <- v + 1
  if (key_of_predTs("2026-11-09T23:00:00.000Z") != 498407) v <- v + 1
  if (key_of_predTs("2026-11-28T11:00:00.000Z") != 498851) v <- v + 1
  if (key_of_predTs("2020-01-01T00:00:00.000Z") != 438288) v <- v + 1
  if (key_of_predTs("1970-01-01T00:00:00.000Z") != 0) v <- v + 1
  add_count("U03_stretch", v)

  v <- 0
  lt <- list(list("0.499999", 1, "step caused it"), list("0.500000", 1, "in between"),
             list("0.799999", 1, "in between"), list("0.800000", 1, "step did not cause it"),
             list("", 1, "no conclusion (no data)"), list("0.400000", 0, "no conclusion (fidelity)"),
             list("0.900000", 0, "no conclusion (fidelity)"))
  for (x in lt) if (label_of(x[[1]], x[[2]]) != x[[3]]) v <- v + 1
  add_count("U04_label", v)

  v <- 0
  clk <- function(L) { Qc <- min(max(L, 1400.0), 20000.0); 98.2 * (Qc ^ -0.3935) }
  ct <- list(c(1400, 5.676885120), c(500, 5.676885120), c(20000, 1.993683362),
             c(30000, 1.993683362), c(5000, 3.440066128))
  for (x in ct) if (abs(clk(x[1]) - x[2]) > 1e-9) v <- v + 1
  add_count("U05_clock", v)

  v <- 0
  hv0 <- make_hv(c(1000.0, 2000.0, NA, 4000.0), 0)
  tv <- function(tau) truth_vec(tau, hv0)
  ex <- list(c(2250000, 1250), c(1350000, 1000), c(5400000, 2000), c(8100000, 2000), c(8550000, 4000))
  for (x in ex) { r <- tv(x[1]); if (is.na(r) || r != x[2]) v <- v + 1 }
  if (!is.na(tv(19350005))) v <- v + 1
  if (!(in_range(500.0) && !in_range(499.9) && in_range(500000.0) && !in_range(500000.1))) v <- v + 1
  add_count("U06_truth", v)

  v <- 0
  if (med_of(c(1, 2, 3, 4)) != 2.5) v <- v + 1
  if (med_of(as.numeric(1:11)) != 6) v <- v + 1
  if (pct_of(as.numeric(1:11), 0.9) != 10) v <- v + 1
  if (abs(pct_of(as.numeric(1:10), 0.9) - 9.1) > 1e-9) v <- v + 1
  if (abs((abs(105.0 - 100.0) / abs(100.0)) * 100.0 - 5) > 1e-9) v <- v + 1
  if (abs((abs(-90.0 - -100.0) / abs(-100.0)) * 100.0 - 10) > 1e-9) v <- v + 1
  add_count("U07_stats", v)

  v <- 0
  if (mic("0.500000") != 500000) v <- v + 1
  if (mic("-0.020000") != -20000) v <- v + 1
  if (mic("10.000000") != 10000000) v <- v + 1
  if (mic("0.000000") != 0) v <- v + 1
  add_count("U08_mic", v)
}

## ---------- S01 to S10 ----------
inputs <- list(
  S01_sha_shadow_S = c("replay_S/shadow_L.csv", "0e79470fdb8426d67654c7a2437ed90894042874eeab11f0f56ae38570347e21", 110337085),
  S02_sha_shadow_R = c("replay_R/shadow_L.csv", "d3489b7febf693152f155af08c5eeb66a08b0264c47bf97bb3757c3482796e72", 110336805),
  S03_sha_learn_S = c("replay_S/learn_L.csv", "8ef347a1cb7de1e86716c5fa83f81d551feba09358c127974979b28a75680127", 5204406),
  S04_sha_learn_R = c("replay_R/learn_L.csv", "2940143e6e66948fabc2a1cfe470a37a802a82dea796095f1008dc5bb7b4bc57", 5205782),
  S05_sha_bins_S = c("replay_S/bins_L.csv", "2ba9a8027303e6977f7e025207b1ee85007cbd5421455b2884034855f0e08c6c", 1660895),
  S06_sha_bins_R = c("replay_R/bins_L.csv", "ea1a3613808ca8f57189be7435f521289d471931eb9b406f2e0b0c2454881843", 1661282),
  S07_sha_hourly_S = c("data/hourly_S.csv", "24a793c5676cfbb21467dcaf31762190ace079b7c389f16fc2406dc03b86d73f", 10164240),
  S08_sha_hourly_R = c("data/hourly_R.csv", "ae1997951c031e34b22d9dc30a6957e599179d07fe18a3e2323fc4fdf2b91634", 10164409),
  S09_sha_fidelity = c("data/fidelity_S_vs_log.csv", "6345c0262a365b872752d3059d5c80e6f8dda6995682e2d9b49370991362fbb1", 126077),
  S10_sha_tick_log = c("data/raw/supabase/tick_log.json", "931341e89c8603c94398896a0bb0bea38348a6ebf7c8eec3ecf310ed0955874b", 1060176))
for (id in names(inputs)) {
  x <- inputs[[id]]
  sh <- unname(tools::sha256sum(x[1]))
  by <- file.size(x[1])
  add_check(id, paste0(x[2], ":", sprintf("%d", as.numeric(x[3]))), paste0(sh, ":", sprintf("%d", by)))
}

## ---------- read files ----------
P <- list(shS = "replay_S/shadow_L.csv", shR = "replay_R/shadow_L.csv",
          lnS = "replay_S/learn_L.csv", lnR = "replay_R/learn_L.csv",
          bnS = "replay_S/bins_L.csv", bnR = "replay_R/bins_L.csv",
          hoS = "data/hourly_S.csv", hoR = "data/hourly_R.csv", fid = "data/fidelity_S_vs_log.csv")
SH_COLS <- c("predTs", "predictedCFS", "rawUnc", "corrUsed", "lfCap", "porQ")
read_shadow <- function(p) {
  h <- strsplit(readLines(p, n = 1), ",", fixed = TRUE)[[1]]
  cc <- setNames(rep("NULL", length(h)), h)
  cc[SH_COLS] <- "character"
  d <- read.csv(p, header = TRUE, colClasses = cc, quote = "", comment.char = "",
                na.strings = character(0), stringsAsFactors = FALSE)
  list(d = d, hdr = h)
}
shS <- read_shadow(P$shS); shR <- read_shadow(P$shR)
linesS <- readLines(P$shS); linesR <- readLines(P$shR)
nfS <- count.fields(P$shS, sep = ",", quote = "", comment.char = "", blank.lines.skip = FALSE)
nfR <- count.fields(P$shR, sep = ",", quote = "", comment.char = "", blank.lines.skip = FALSE)

## generic simple table reader (readLines + strsplit with sentinel)
read_tab <- function(p, trim = FALSE) {
  lines <- readLines(p)
  if (trim) {
    while (length(lines) > 0 && trimws(lines[length(lines)]) == "") lines <- lines[-length(lines)]
    lines <- trimws(lines)
  }
  sp <- strsplit(paste0(lines, "x"), ",", fixed = TRUE)
  nf <- lengths(sp)
  hdr <- sub("x$", "", sp[[1]][nf[1]]); hname <- sp[[1]]; hname[nf[1]] <- hdr
  list(sp = sp[-1], nf = nf[-1], hdr = hname, hdr_nf = nf[1], nlines = length(lines))
}
get_col <- function(tb, name) {
  k <- match(name, tb$hdr)
  if (is.na(k)) stop(paste("missing column", name))
  if (any(tb$nf != tb$hdr_nf)) stop("field count differs from header")
  v <- vapply(tb$sp, function(f) f[k], "")
  if (k == tb$hdr_nf) v <- substr(v, 1, nchar(v) - 1)
  v
}
lnS <- read_tab(P$lnS); lnR <- read_tab(P$lnR)
bnS <- read_tab(P$bnS); bnR <- read_tab(P$bnR)
hoS <- read_tab(P$hoS, trim = TRUE); hoR <- read_tab(P$hoR, trim = TRUE)
fid <- read_tab(P$fid)

## ---------- S11 ----------
{
  v <- 0
  once <- function(hdr, nms) sum(vapply(nms, function(n) sum(hdr == n) != 1, TRUE))
  v <- v + once(shS$hdr, SH_COLS) + once(shR$hdr, SH_COLS)
  v <- v + once(lnS$hdr, c("valHourTs", "cell", "outcome")) + once(lnR$hdr, c("valHourTs", "cell", "outcome"))
  v <- v + once(bnS$hdr, c("ts", "cell", "emaMeanError", "count")) + once(bnR$hdr, c("ts", "cell", "emaMeanError", "count"))
  HH <- "timestamp,por_now,por_lagged,ef_stage,lf_discharge,lf_stage,water_temp_c,monocacy,goose,broad_run,seneca,travel_time_h"
  v <- v + (paste(hoS$hdr, collapse = ",") != HH) + (paste(hoR$hdr, collapse = ",") != HH)
  v <- v + once(hoS$hdr, c("timestamp", "lf_discharge")) + once(hoR$hdr, c("timestamp", "lf_discharge"))
  FC <- c("run_hour", "log_out", "log_in_lf_q", "log_in_por_q", "log_raw_cfs", "log_corr_c", "log_final_cfs",
          "replay_predTs", "replay_rawUnc", "replay_corrUsed", "replay_predictedCFS", "replay_lfCap", "replay_porQ")
  v <- v + once(fid$hdr, FC)
  v <- v + (length(shS$hdr) != 87) + (length(shR$hdr) != 87)
  v <- v + sum(nfS != 87) + sum(nfR != 87)
  add_count("S11_headers", v)
}

## ---------- S12 ----------
{
  v <- 0
  v <- v + (nrow(shS$d) != 131431) + (nrow(shR$d) != 131431)
  v <- v + (length(linesS) - 1 != 131431) + (length(linesR) - 1 != 131431)
  v <- v + (length(lnS$sp) != 23722) + (length(lnR$sp) != 23728)
  v <- v + (length(bnS$sp) != 23685) + (length(bnR$sp) != 23691)
  v <- v + (length(hoS$sp) != 130860) + (length(hoR$sp) != 130860)
  v <- v + (length(fid$sp) != 452)
  add_count("S12_rows", v)
}

## ---------- columns ----------
dS <- shS$d; dR <- shR$d
for (nm in c("lnS", "lnR")) {
  tb <- get(nm)
  assign(paste0(nm, "_v"), data.frame(valHourTs = get_col(tb, "valHourTs"), cell = get_col(tb, "cell"),
                                      outcome = get_col(tb, "outcome")))
}
for (nm in c("bnS", "bnR")) {
  tb <- get(nm)
  assign(paste0(nm, "_v"), data.frame(ts = get_col(tb, "ts"), cell = get_col(tb, "cell"),
                                      ema = get_col(tb, "emaMeanError"), count = get_col(tb, "count")))
}
FIDc <- lapply(setNames(FC, FC), function(n) get_col(fid, n))
FID <- as.data.frame(FIDc)

## hourly
hts <- get_col(hoS, "timestamp"); hlf <- get_col(hoS, "lf_discharge")
htsR <- get_col(hoR, "timestamp"); hlfR <- get_col(hoR, "lf_discharge")
h_form_bad <- sum(!grepl("^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:00$", hts))
if (h_form_bad > 0) stop("hourly stamp not of the form YYYY-MM-DD HH:00")
hK <- hourkey(as.numeric(substr(hts, 1, 4)), as.numeric(substr(hts, 6, 7)),
              as.numeric(substr(hts, 9, 10)), as.numeric(substr(hts, 12, 13)))
h_dups <- sum(duplicated(hK))
K0h <- hK[1]
hlfn <- as.numeric(hlf)
if (any(is.na(hlfn[hlf != ""]))) stop("non-numeric lf_discharge")
hlfn[hlf == ""] <- NA_real_
harr <- rep(NA_real_, max(hK) - K0h + 1)
for (i in seq_along(hK)) { k <- hK[i] - K0h + 1; if (!is.na(hlfn[i])) harr[k] <- hlfn[i] else harr[k] <- harr[k] }
## literal: an absent/blank value is not in the map; a later non-blank value overwrites
hv <- make_hv(harr, K0h)

## ---------- S13 ----------
{
  v <- 0
  for (d in list(dS, dR)) {
    ok <- form_ok(d$predTs)
    v <- v + sum(!ok)
    K <- key_of_predTs(d$predTs)
    v <- v + sum(is.na(K))
    Kd <- diff(K)
    v <- v + sum(is.na(Kd) | Kd != 1)
    v <- v + (K[1] != 367421 || is.na(K[1])) + (K[length(K)] != 498851 || is.na(K[length(K)]))
  }
  for (b in list(bnS_v, bnR_v)) {
    n <- nrow(b)
    v <- v + sum(b$ts[-1] < b$ts[-n])
    v <- v + sum(duplicated(paste(b$ts, b$cell, sep = "|")))
  }
  add_count("S13_grid", v)
}
KS <- key_of_predTs(dS$predTs); KR <- key_of_predTs(dR$predTs)

## ---------- S14 ----------
add_count("S14_hourly_lf_equal", sum(hts != htsR | hlf != hlfR) + abs(length(hts) - length(htsR)))

## ---------- estimate hours ----------
prep <- function(d, K) {
  est <- d$predictedCFS != "" & d$rawUnc != "" & d$corrUsed != ""
  pc <- as.numeric(d$predictedCFS); ru <- as.numeric(d$rawUnc); cu <- as.numeric(d$corrUsed)
  lf <- as.numeric(d$lfCap)
  if (any(is.na(pc[est])) || any(is.na(ru[est])) || any(is.na(cu[est]))) stop("non-numeric estimate")
  if (any(is.na(lf[d$lfCap != ""]))) stop("non-numeric lfCap")
  t <- K * 3600000.0
  Y1 <- hv(K)
  Qc <- pmin(pmax(lf, 1400.0), 20000.0)
  clock <- 98.2 * (Qc ^ -0.3935)
  tau <- t + clock * 3600000.0
  Y2 <- truth_vec(tau, hv)
  Y2[is.na(lf)] <- NA_real_
  u <- ru - cu
  list(est = est, pc = pc, ru = ru, cu = cu, lf = lf, Y1 = Y1, Y2 = Y2, u = u, d10 = substr(d$predTs, 1, 10),
       predTs = d$predTs)
}
RS <- prep(dS, KS); RR <- prep(dR, KR)

## ---------- B01 B02 B03 ----------
{
  v <- sum(xor(RS$est, RR$est)) + sum(RS$est & RR$est & dS$lfCap != dR$lfCap)
  add_count("B01_est_sets_equal", v)
  v <- 0
  for (R in list(RS, RR)) {
    e <- R$est
    shown <- floor(pmin(R$u[e], 1.2 * R$lf[e]) + 0.5)
    bad <- is.na(shown) | is.na(R$pc[e]) | shown != R$pc[e]
    v <- v + sum(bad)
  }
  add_count("B02_shown_rule", v)
  ## B03 (Clarification 1 applied): text comparisons, each fidelity row counts at most once
  F <- FID
  hasr <- F$replay_predTs != ""
  expect_ts <- paste0(gsub(" ", "T", F$run_hour, fixed = TRUE), ":00.000Z")
  mpos <- match(F$replay_predTs, dS$predTs)
  bad <- rep(FALSE, nrow(F))
  for (i in which(hasr)) {
    b <- FALSE
    if (F$replay_predTs[i] != expect_ts[i]) b <- TRUE
    j <- mpos[i]
    if (is.na(j)) b <- TRUE else {
      if (F$replay_rawUnc[i] != dS$rawUnc[j]) b <- TRUE
      if (F$replay_corrUsed[i] != dS$corrUsed[j]) b <- TRUE
      if (F$replay_predictedCFS[i] != dS$predictedCFS[j]) b <- TRUE
      if (F$replay_lfCap[i] != dS$lfCap[j]) b <- TRUE
      if (F$replay_porQ[i] != dS$porQ[j]) b <- TRUE
    }
    bad[i] <- b
  }
  for (i in which(!hasr)) {
    pt <- expect_ts[i]
    j <- match(pt, dS$predTs)
    if (!is.na(j) && RS$est[j]) bad[i] <- TRUE
  }
  add_count("B03_fidelity_join", sum(bad))
}

## ---------- E01 E02 ----------
{
  dl <- linesS[-1]; rl <- linesR[-1]
  m <- dS$predTs < "2026-10-08T21:00:00.000Z"
  add_count("E01_equal_before_change", sum(dl[m] != rl[m]))
  w <- which(dl != rl)
  add_check("E02_first_differing_hour", "", if (length(w) == 0) "" else dS$predTs[w[1]], info = TRUE)
}

## ---------- G ----------
{
  cnt <- function(R, lo, hi) sum(R$est & R$d10 >= lo & R$d10 <= hi)
  chk <- function(id, exp, lo, hi) add_check(id, exp, paste0(cnt(RS, lo, hi), ":", cnt(RR, lo, hi)))
  chk("G01_hours_s1", "888:888", "2026-10-08", "2026-11-13")
  chk("G02_hours_s2", "312:312", "2026-11-14", "2026-11-26")
  chk("G03_hours_s3", "36:36", "2026-11-27", "2026-11-28")
  chk("G04_hours_oct1_7", "168:168", "2026-10-01", "2026-10-07")
}

## ---------- cells ----------
CELLS <- c("0-3000_rising", "0-3000_steady", "0-3000_falling", "3000-6000_rising", "3000-6000_steady",
           "3000-6000_falling", "6000-12000_rising", "6000-12000_steady", "6000-12000_falling",
           "12000-25000_rising", "12000-25000_steady", "12000-25000_falling", "25000-50000_steady",
           "25000-50000_falling")
ucells <- sort(unique(c(bnS_v$cell[bnS_v$ts >= "2026-10-08T00:00:00.000Z"],
                        bnR_v$cell[bnR_v$ts >= "2026-10-08T00:00:00.000Z"])))
add_check("G05_cells", "14", sprintf("%d", length(ucells)))
T04_val <- if (identical(ucells, sort(CELLS))) 0 else 1

## ---------- Table 1 ----------
days <- c(sprintf("2026-10-%02d", 1:31), sprintf("2026-11-%02d", 1:28))
t1_header <- "scope,key,stretch,run,n_hours,n_y1,shown_y1_ratio_median,shown_y1_ratio_mean,shown_y1_mape,raw_y1_ratio_median,raw_y1_ratio_mean,raw_y1_mape,n_y2,shown_y2_ratio_median,shown_y2_ratio_mean,shown_y2_mape,raw_y2_ratio_median,raw_y2_ratio_mean,raw_y2_mape,n_capped,cap_share,corr_mean"
ratio_stats <- function(x, Y) {
  n <- length(x)
  if (n == 0) return(list(f = c("", "", ""), mape = NA_real_))
  ra <- (x / Y) * 100.0
  er <- ((x - Y) / Y) * 100.0
  mape <- seqsum(abs(er)) / n
  list(f = c(fmt6(med_of(ra)), fmt6(seqsum(ra) / n), fmt6(mape)), mape = mape)
}
group_row <- function(R, idx, scope, key, stretch, run) {
  n <- length(idx)
  v1 <- idx[in_range(R$Y1[idx])]
  v2 <- idx[in_range(R$Y2[idx])]
  s1 <- ratio_stats(R$pc[v1], R$Y1[v1]); r1 <- ratio_stats(R$ru[v1], R$Y1[v1])
  s2 <- ratio_stats(R$pc[v2], R$Y2[v2]); r2 <- ratio_stats(R$ru[v2], R$Y2[v2])
  ncap <- sum(R$u[idx] > (1.2 * R$lf[idx]))
  capshare <- if (n == 0) "" else fmt6(ncap / n)
  corr <- if (n == 0) "" else fmt6(seqsum(R$cu[idx]) / n)
  f <- c(scope, key, stretch, run, fmtd(n), fmtd(length(v1)), s1$f, r1$f, fmtd(length(v2)), s2$f, r2$f,
         fmtd(ncap), capshare, corr)
  list(f = f, n_y1 = length(v1), n_y2 = length(v2), s1 = s1$mape, r1 = r1$mape, s2 = s2$mape, r2 = r2$mape)
}
post <- function(R) which(R$est & R$predTs >= "2026-10-01T00:00:00.000Z")
rows1 <- list(); keep1 <- list()
IDX <- list(S = post(RS), R = post(RR)); RUNS <- list(S = RS, R = RR)
for (dd in days) {
  for (run in c("S", "R")) {
    R <- RUNS[[run]]; ix <- IDX[[run]]
    ii <- ix[R$d10[ix] == dd]
    g <- group_row(R, ii, "day", dd, stretch_of(dd), run)
    rows1[[length(rows1) + 1]] <- g$f
    keep1[[paste0("day|", dd, "|", run)]] <- g
  }
}
for (sk in c("1", "2", "3")) {
  for (run in c("S", "R")) {
    R <- RUNS[[run]]; ix <- IDX[[run]]
    ii <- ix[stretch_of(R$d10[ix]) == sk]
    g <- group_row(R, ii, "stretch", sk, sk, run)
    rows1[[length(rows1) + 1]] <- g$f
    keep1[[paste0("stretch|", sk, "|", run)]] <- g
  }
}
if (length(rows1) != 124) stop("table1 rows")
write_lines_file(c(t1_header, vapply(rows1, paste, "", collapse = ",")), file.path(OUT, "table1_daily_stretch.csv"))

## ---------- Table 4 ----------
{
  F <- FID
  base <- F$run_hour >= "2026-11-10 21:00" & F$log_out == "predicted" & F$log_final_cfs != "" &
    F$replay_predictedCFS != "" & F$replay_rawUnc != "" & F$replay_corrUsed != ""
  Fb <- F[base, ]
  splits <- list(all = rep(TRUE, nrow(Fb)),
                 before_switch = Fb$run_hour <= "2026-11-13 19:00",
                 switch_to_nov26 = Fb$run_hour > "2026-11-13 19:00" & Fb$run_hour < "2026-11-27 00:00",
                 nov27_28 = Fb$run_hour >= "2026-11-27 00:00")
  vars <- list(model_before_correction = c("replay_rawUnc", "log_raw_cfs"),
               little_falls_held = c("replay_lfCap", "log_in_lf_q"),
               point_of_rocks = c("replay_porQ", "log_in_por_q"),
               number_shown = c("replay_predictedCFS", "log_final_cfs"),
               correction_cfs = c("replay_corrUsed", "log_corr_c"))
  rows4 <- character(0); t4pass <- NA; t4n <- NA; t4med <- NA
  for (sn in names(splits)) {
    sm <- splits[[sn]]
    for (vn in names(vars)) {
      ta <- Fb[[vars[[vn]][1]]][sm]; tb <- Fb[[vars[[vn]][2]]][sm]
      both <- ta != "" & tb != ""
      a <- as.numeric(ta[both]); b <- as.numeric(tb[both])
      if (any(is.na(a)) || any(is.na(b))) stop("non-numeric in fidelity")
      if (vn == "correction_cfs") {
        d <- abs(a - b)
      } else {
        keep <- b != 0.0
        d <- (abs(a[keep] - b[keep]) / abs(b[keep])) * 100.0
      }
      n <- length(d)
      if (n == 0) { md <- ""; p9 <- ""; mx <- "" } else {
        md <- fmt6(med_of(d)); p9 <- fmt6(pct_of(d, 0.9)); mx <- fmt6(max(d))
      }
      pass <- ""
      if (sn == "all" && vn == "model_before_correction") {
        pass <- if (n >= 1 && mic(md) <= 3000000) 1 else 0
        t4pass <- pass; t4n <- n; t4med <- md
      }
      rows4 <- c(rows4, paste(sn, vn, fmtd(n), md, p9, mx, if (pass == "") "" else fmtd(pass), sep = ","))
    }
  }
  write_lines_file(c("split,variable,n,median,p90,max,pass", rows4), file.path(OUT, "table4_fidelity.csv"))
  base_n <- sum(base)
}

## ---------- Table 2 ----------
{
  gS <- keep1[["stretch|2|S"]]; gR <- keep1[["stretch|2|R"]]
  spec <- list(c("shown", "y1"), c("shown", "y2"), c("raw", "y1"), c("raw", "y2"))
  rows2 <- character(0); lab <- ""
  for (i in 1:4) {
    sp <- spec[[i]]
    nS <- if (sp[2] == "y1") gS$n_y1 else gS$n_y2
    nR <- if (sp[2] == "y1") gR$n_y1 else gR$n_y2
    mS <- gS[[paste0(if (sp[1] == "shown") "s" else "r", if (sp[2] == "y1") "1" else "2")]]
    mR <- gR[[paste0(if (sp[1] == "shown") "s" else "r", if (sp[2] == "y1") "1" else "2")]]
    ratio <- if (is.na(mS) || is.na(mR) || mS == 0.0) "" else fmt6(mR / mS)
    if (i == 1) lab <- label_of(ratio, t4pass)
    rows2 <- c(rows2, paste(sp[1], sp[2], fmtd(nS), fmtd(nR), fmt6(mS), fmt6(mR), ratio, fmtd(t4pass),
                            if (i == 1) lab else "", sep = ","))
  }
  write_lines_file(c("measure,yardstick,n_S,n_R,mape_S,mape_R,ratio_R_over_S,fidelity_pass,label", rows2),
                   file.path(OUT, "table2_reading.csv"))
}

## ---------- Table 3 ----------
days3 <- c(sprintf("2026-10-%02d", 8:31), sprintf("2026-11-%02d", 1:28))
learn_v <- list(S = lnS_v, R = lnR_v); bins_v <- list(S = bnS_v, R = bnR_v)
for (run in c("S", "R")) {
  l <- learn_v[[run]]; l$d10 <- substr(l$valHourTs, 1, 10); learn_v[[run]] <- l
}
cnt_tab <- function(l, outcome) {
  sel <- l$outcome == outcome & l$d10 >= "2026-10-08" & l$d10 <= "2026-11-28"
  table(paste(l$d10[sel], l$cell[sel], sep = "|"))
}
rows3 <- character(0)
cnts <- list()
for (run in c("S", "R")) cnts[[run]] <- list(sc = cnt_tab(learn_v[[run]], "learned"), hs = cnt_tab(learn_v[[run]], "hard_skipped"))
getc <- function(tab, key) { v <- tab[key]; if (is.na(v)) 0 else as.numeric(v) }
## ema/count per run, cell
bcell <- list()
for (run in c("S", "R")) {
  b <- bins_v[[run]]
  for (cl in CELLS) {
    sel <- b$cell == cl
    bcell[[paste(run, cl)]] <- list(d = substr(b$ts[sel], 1, 10), ema = b$ema[sel], cnt = b$count[sel])
  }
}
sum_sc <- c(S = 0, R = 0)
for (dd in days3) {
  for (cl in CELLS) {
    for (run in c("S", "R")) {
      bc <- bcell[[paste(run, cl)]]
      k <- sum(bc$d <= dd)
      if (k == 0) { ema <- ""; ce <- "" } else {
        e <- as.numeric(bc$ema[k]); c0 <- as.numeric(bc$cnt[k])
        if (is.na(e) || is.na(c0)) stop("bins value not numeric")
        ema <- fmt6(e); ce <- fmtd(c0)
      }
      key <- paste(dd, cl, sep = "|")
      ns <- getc(cnts[[run]]$sc, key); nh <- getc(cnts[[run]]$hs, key)
      sum_sc[run] <- sum_sc[run] + ns
      rows3 <- c(rows3, paste(dd, cl, run, ema, ce, fmtd(ns), fmtd(nh), sep = ","))
    }
  }
}
if (length(rows3) != 1456) stop("table3 rows")
write_lines_file(c("day,cell,run,ema_end,count_end,n_scored,n_hard_skipped", rows3),
                 file.path(OUT, "table3_learning_path.csv"))
rows3b <- character(0); sum_tot <- c(S = 0, R = 0)
for (cl in CELLS) {
  for (sk in c("1", "2", "3")) {
    for (run in c("S", "R")) {
      l <- learn_v[[run]]
      sel <- l$cell == cl & stretch_of(l$d10) == sk & l$d10 <= "2026-11-28"
      ns <- sum(sel & l$outcome == "learned"); nh <- sum(sel & l$outcome == "hard_skipped")
      sum_tot[run] <- sum_tot[run] + ns
      rows3b <- c(rows3b, paste(cl, sk, run, fmtd(ns), fmtd(nh), sep = ","))
    }
  }
}
if (length(rows3b) != 84) stop("stretch totals rows")
write_lines_file(c("cell,stretch,run,n_scored,n_hard_skipped", rows3b), file.path(OUT, "table3_stretch_totals.csv"))

## ---------- Table 5 ----------
{
  F <- FID
  win <- F$run_hour >= "2026-11-16 18:00" & F$run_hour <= "2026-11-17 16:00"
  runs <- sum(win); failed <- sum(win & F$log_out == "error"); pred <- sum(win & F$log_out == "predicted")
  hrs <- c(sprintf("2026-11-16 %02d:00", 18:23), sprintf("2026-11-17 %02d:00", 0:16))
  if (length(hrs) != 23) stop("window hours")
  nopred <- sum(vapply(hrs, function(h) !any(F$run_hour == h & F$log_out == "predicted"), TRUE))
  l <- lnS_v
  wl <- l$valHourTs >= "2026-11-16T18:00:00.000Z" & l$valHourTs <= "2026-11-17T16:00:00.000Z"
  sc_w <- sum(wl & l$outcome == "learned"); hs_w <- sum(wl & l$outcome == "hard_skipped")
  items <- c("runs", "runs_failed", "runs_predicted", "hours_in_window", "hours_without_predicted_run",
             "scored_in_window_S", "hard_skipped_in_window_S")
  vals <- c(runs, failed, pred, 23, nopred, sc_w, hs_w)
  write_lines_file(c("item,value", paste(items, fmtd(vals), sep = ",")), file.path(OUT, "table5_outage.csv"))
  t5 <- setNames(vals, items)
}

## ---------- row accounting ----------
{
  ra <- character(0)
  add_ra <- function(scope, steps, conds, left_vec, start) {
    rin <- start
    ra <<- c(ra, paste(scope, 0, steps[1], rin, 0, rin, sep = ","))
    for (i in seq_along(conds)) {
      ra <<- c(ra, paste(scope, i, conds[i], rin, rin - left_vec[i], left_vec[i], sep = ","))
      rin <- left_vec[i]
    }
  }
  acct <- list()
  for (run in c("S", "R")) {
    d <- if (run == "S") dS else dR; R <- RUNS[[run]]
    n0 <- nrow(d)
    keepA <- R$est; keepB <- keepA & d$predTs >= "2026-10-01T00:00:00.000Z"
    ra <- c(ra, paste0("shadow_", run, ",0,read,", n0, ",0,", n0),
            paste0("shadow_", run, ",1,no_estimate,", n0, ",", n0 - sum(keepA), ",", sum(keepA)),
            paste0("shadow_", run, ",2,before_2026-10-01,", sum(keepA), ",", sum(keepA) - sum(keepB), ",", sum(keepB)))
    acct[[run]] <- keepB
  }
  y1l <- list(); y2l <- list()
  for (run in c("S", "R")) {
    R <- RUNS[[run]]; s <- which(acct[[run]])
    a0 <- length(s)
    present <- !is.na(R$Y1[s]); a1 <- sum(present)
    inr <- in_range(R$Y1[s]); a2 <- sum(inr)
    ra <- c(ra, paste0("y1_", run, ",0,start,", a0, ",0,", a0),
            paste0("y1_", run, ",1,y1_missing,", a0, ",", a0 - a1, ",", a1),
            paste0("y1_", run, ",2,y1_out_of_range,", a1, ",", a1 - a2, ",", a2))
    y1l[[run]] <- a2
  }
  for (run in c("S", "R")) {
    R <- RUNS[[run]]; d <- if (run == "S") dS else dR; s <- which(acct[[run]])
    a0 <- length(s)
    nb <- d$lfCap[s] != ""; b1 <- sum(nb)
    pm <- nb & !is.na(R$Y2[s]); b2 <- sum(pm)
    ir <- pm & in_range(R$Y2[s]); b3 <- sum(ir)
    ra <- c(ra, paste0("y2_", run, ",0,start,", a0, ",0,", a0),
            paste0("y2_", run, ",1,lfcap_blank,", a0, ",", a0 - b1, ",", b1),
            paste0("y2_", run, ",2,y2_missing,", b1, ",", b1 - b2, ",", b2),
            paste0("y2_", run, ",3,y2_out_of_range,", b2, ",", b2 - b3, ",", b3))
    y2l[[run]] <- b3
  }
  for (run in c("S", "R")) {
    l <- learn_v[[run]]
    n0 <- nrow(l); k1 <- sum(!(l$valHourTs < "2026-10-08T00:00:00.000Z"))
    k2 <- sum(!(l$valHourTs < "2026-10-08T00:00:00.000Z") & !(l$d10 > "2026-11-28"))
    ra <- c(ra, paste0("learn_", run, ",0,read,", n0, ",0,", n0),
            paste0("learn_", run, ",1,before_2026-10-08,", n0, ",", n0 - k1, ",", k1),
            paste0("learn_", run, ",2,after_2026-11-28,", k1, ",", k1 - k2, ",", k2))
  }
  F <- FID
  f0 <- nrow(F)
  m1 <- F$run_hour >= "2026-11-10 21:00"; f1 <- sum(m1)
  m2 <- m1 & F$log_out == "predicted" & F$log_final_cfs != ""; f2 <- sum(m2)
  m3 <- m2 & F$replay_predictedCFS != "" & F$replay_rawUnc != "" & F$replay_corrUsed != ""; f3 <- sum(m3)
  ra <- c(ra, paste0("fidelity,0,read,", f0, ",0,", f0),
          paste0("fidelity,1,before_2026-11-10_21:00,", f0, ",", f0 - f1, ",", f1),
          paste0("fidelity,2,log_not_predicted,", f1, ",", f1 - f2, ",", f2),
          paste0("fidelity,3,no_replay_estimate,", f2, ",", f2 - f3, ",", f3))
  if (f3 != base_n) stop("fidelity base set mismatch")
  if (length(ra) != 30) stop("row accounting rows")
  write_lines_file(c("scope,step,condition,rows_in,rows_dropped,rows_left", ra), file.path(OUT, "row_accounting.csv"))
  ## internal consistency stated in section 11
  for (run in c("S", "R")) {
    sy1 <- 0; sy2 <- 0
    for (dd in days) { g <- keep1[[paste0("day|", dd, "|", run)]]; sy1 <- sy1 + g$n_y1; sy2 <- sy2 + g$n_y2 }
    if (sy1 != y1l[[run]] || sy2 != y2l[[run]]) stop(paste("row accounting disagrees with Table 1 sums", run))
  }
}

## ---------- T ----------
{
  v <- 0
  for (run in c("S", "R")) {
    l <- learn_v[[run]]
    v <- v + sum(l$outcome != "learned" & l$outcome != "hard_skipped")
  }
  for (run in c("S", "R")) {
    l <- learn_v[[run]]
    v <- v + abs(sum_sc[run] - sum(l$outcome == "learned" & l$d10 >= "2026-10-08" & l$d10 <= "2026-11-28"))
  }
  add_count("T01_learn_scored", v)
  v <- 0
  for (run in c("S", "R")) {
    b <- bins_v[[run]]; d10 <- substr(b$ts, 1, 10)
    v <- v + abs(sum(d10 >= "2026-10-08" & d10 <= "2026-11-28") - sum_sc[run])
  }
  add_count("T02_bins_reconcile", v)
  v <- 0
  for (dd in sprintf("2026-10-%02d", 1:7)) {
    a <- keep1[[paste0("day|", dd, "|S")]]$f; b <- keep1[[paste0("day|", dd, "|R")]]$f
    v <- v + sum(a[-4] != b[-4])
  }
  add_count("T03_equal_oct1_7", v)
  add_count("T04_cells_rule", T04_val)
  add_count("T05_outage_sum", t5["runs"] - t5["runs_failed"] - t5["runs_predicted"])
  add_count("T06_totals_reconcile", abs(sum_tot["S"] - sum_sc["S"]) + abs(sum_tot["R"] - sum_sc["R"]))
}
add_check("F01_fidelity_base_n", "", sprintf("%d", t4n), info = TRUE)
add_check("F02_fidelity_median", "", t4med, info = TRUE)
add_check("F03_fidelity_pass", "", sprintf("%d", t4pass), info = TRUE)
add_check("F04_runs_failed", "", sprintf("%d", t5["runs_failed"]), info = TRUE)
add_check("F05_label", "", label_of({
  gS <- keep1[["stretch|2|S"]]; gR <- keep1[["stretch|2|R"]]
  if (is.na(gS$s1) || is.na(gR$s1) || gS$s1 == 0.0) "" else fmt6(gR$s1 / gS$s1)
}, t4pass), info = TRUE)
if (length(checks) != 43) stop("check count")
write_checks()
cat("done; hourly dups:", h_dups, "elapsed", format(Sys.time() - t_start), "\n")
