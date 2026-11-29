Sys.setlocale("LC_COLLATE", "C")
# run_all.R : R analyst, ANALYSIS_SPEC.md version 1.3. Run from the study folder:
#   Rscript --vanilla r/run_all.R
T0 <- proc.time()[["elapsed"]]
OUT <- "r"
dir.create(OUT, showWarnings = FALSE)
msg <- function(...) cat(sprintf("[%7.1fs] %s\n", proc.time()[["elapsed"]] - T0, paste0(...)))
options(warn = 1)

HOUR <- 3600000.0
CENTER <- 1350000.0

# ---------------------------------------------------------------- checks machinery
FAMS <- c("U", "S", "B", "G", "GE", "AC", "FB", "RH", "IC", "BD", "RB", "CA", "CB", "CC", "D", "HE", "X", "M", "I")
CHE <- new.env()
CHE$fam <- character(0); CHE$id <- character(0); CHE$exp <- character(0); CHE$got <- character(0); CHE$res <- character(0)
chk_add <- function(fam, id, exp, got, res) {
  CHE$fam <- c(CHE$fam, fam); CHE$id <- c(CHE$id, id); CHE$exp <- c(CHE$exp, exp)
  CHE$got <- c(CHE$got, got); CHE$res <- c(CHE$res, res)
}
chk_add_vec <- function(fam, id, exp, got, res) {
  CHE$fam <- c(CHE$fam, rep(fam, length(id))); CHE$id <- c(CHE$id, id); CHE$exp <- c(CHE$exp, exp)
  CHE$got <- c(CHE$got, got); CHE$res <- c(CHE$res, res)
}
write_checks <- function() {
  o <- order(match(CHE$fam, FAMS), seq_along(CHE$fam))
  body <- paste(CHE$id[o], CHE$id[o], CHE$exp[o], CHE$got[o], CHE$res[o], sep = ",")
  writeLines(c("id,description,expected,got,result", body), file.path(OUT, "checks.csv"), sep = "\n")
}
chk_gate <- function(fam) {
  if (any(CHE$res == "F")) {
    write_checks()
    bad <- CHE$id[CHE$res == "F"]
    msg("STOP: stopping check failed in family ", fam, ": ", paste(head(bad, 20), collapse = " "))
    quit(save = "no", status = 1)
  }
}
chk_count <- function(fam, id, got) {   # violation-count check, expected 0
  chk_add(fam, id, "0", sprintf("%.0f", got), if (got == 0) "P" else "F")
}

# ---------------------------------------------------------------- basic functions
rnd <- function(v) floor(v + 0.5)
isT <- function(x) !is.na(x) & x
num <- function(s) suppressWarnings(as.numeric(s))
fmt6 <- function(x) {
  s <- sprintf("%.6f", x)
  s[s == "-0.000000"] <- "0.000000"
  s[is.na(x)] <- ""
  s
}
fmtI <- function(x) {
  s <- sprintf("%.0f", x)
  s[is.na(x)] <- ""
  s
}
mic <- function(w) {
  w[!is.na(w) & w == "-0.000000"] <- "0.000000"
  num(gsub(".", "", w, fixed = TRUE))
}

days_civil <- function(Y, M, D) {
  y <- Y - ifelse(M <= 2, 1, 0)
  era <- y %/% 400
  yoe <- y - era * 400
  doy <- (153 * (M + ifelse(M > 2, -3, 9)) + 2) %/% 5 + D - 1
  doe <- yoe * 365 + yoe %/% 4 - yoe %/% 100 + doy
  era * 146097 + doe - 719468
}
Kof <- function(s) {
  Y <- as.numeric(substr(s, 1, 4)); M <- as.numeric(substr(s, 6, 7))
  D <- as.numeric(substr(s, 9, 10)); HH <- as.numeric(substr(s, 12, 13))
  days_civil(Y, M, D) * 24 + HH
}
epoch_ms <- function(s) {
  Y <- as.numeric(substr(s, 1, 4)); M <- as.numeric(substr(s, 6, 7))
  D <- as.numeric(substr(s, 9, 10)); HH <- as.numeric(substr(s, 12, 13))
  MM <- as.numeric(substr(s, 15, 16))
  long <- nchar(s) >= 20
  SS <- ifelse(long, as.numeric(substr(s, 18, 19)), 0)
  mmm <- ifelse(long, as.numeric(substr(s, 21, 23)), 0)
  (days_civil(Y, M, D) * 86400 + HH * 3600 + MM * 60 + SS) * 1000 + mmm
}
rise_to_predts <- function(s) paste0(substr(s, 1, 10), "T", substr(s, 12, 13), ":00:00.000Z")

med <- function(x) {
  n <- length(x); xs <- sort(x)
  if (n %% 2 == 1) xs[(n + 1) / 2] else (xs[n / 2] + xs[n / 2 + 1]) / 2.0
}
pctl <- function(xs, p) {   # xs sorted ascending
  m <- length(xs); pos <- (m - 1) * p; i <- floor(pos); frac <- pos - i
  if (i + 1 > m - 1) xs[i + 1] else xs[i + 1] + frac * (xs[i + 2] - xs[i + 1])
}

getv <- function(vec, idx) {    # the one look-up: absent (NA) outside the array
  n <- length(vec); out <- rep(NA_real_, length(idx))
  ok <- which(!is.na(idx) & idx >= 1 & idx <= n)
  out[ok] <- vec[idx[ok]]
  out
}
Hf <- function(vec, K0h, tau) {   # 3.5: H(map, tau); map = vector indexed by hour key - K0h + 1
  v <- rep(NA_real_, length(tau))
  lo0 <- floor((tau - CENTER) / HOUR) * HOUR
  cLo <- lo0 + CENTER; cHi <- lo0 + HOUR + CENTER
  il <- lo0 / HOUR - K0h + 1
  lo <- getv(vec, il); hi <- getv(vec, il + 1)
  both <- which(!is.na(lo) & !is.na(hi))
  v[both] <- lo[both] + (hi[both] - lo[both]) * ((tau[both] - cLo[both]) / HOUR)
  c1 <- which(is.na(hi) & !is.na(lo) & (tau - cLo) <= HOUR)
  v[c1] <- lo[c1]
  # lo present but hi present is "both"; lo present with hi missing handled in c1; remaining: hi present, lo missing,
  # or lo present and too old (then hi is missing too, so c2 is empty for them)
  c2 <- which(is.na(lo) & !is.na(hi) & (cHi - tau) <= HOUR)
  v[c2] <- hi[c2]
  v
}
inrange <- function(v) !is.na(v) & v >= 500.0 & v <= 500000.0

clock0f <- function(Q) { Qc <- pmin(pmax(Q, 1400.0), 20000.0); 98.2 * Qc^-0.3935 }

err_fn <- function(x, T) ((x - T) / T) * 100.0

y1_fn <- function(L, L3, a, c0) {
  Y0 <- rnd(L)
  ifelse(is.na(L3) | is.na(a), Y0, rnd(L + pmax(0.0, ((L - L3) / 3.0) * (c0 + a))))
}
numbers_fn <- function(L, rawUnc, corrUsed, pred, L3, a, c0) {
  u <- rawUnc - corrUsed
  Y0 <- rnd(L); Y1 <- y1_fn(L, L3, a, c0)
  list(P = pred, N = rnd(u), Y0 = Y0, Y1 = Y1, C125 = rnd(pmin(u, 1.25 * L)), F0 = pmax(pred, Y0),
       C110 = rnd(pmin(u, 1.10 * L)), C130 = rnd(pmin(u, 1.3 * L)), C140 = rnd(pmin(u, 1.4 * L)),
       F1 = pmax(pred, Y1))
}
capped_fn <- function(u, L) u > 1.2 * L

yard_fn <- function(lfvec, lfK0, drvec, drK0, tau, c) {
  fDR <- 7.3 / 9.1
  lagDR <- (fDR * c) * 3600000.0
  xDR <- tau - lagDR
  T1raw <- Hf(lfvec, lfK0, tau)
  D <- Hf(drvec, drK0, xDR)
  list(T1raw = T1raw, xDR = xDR, D = D, T2 = T1raw - D)
}
placebo_fn <- function(drvec, drK0, xDR) Hf(drvec, drK0, xDR - 336.0 * 3600000.0)

step_of <- function(has_est, burnin, T1raw, D, hard, age) {
  n <- length(T1raw)
  s <- rep(0, n); dec <- rep(FALSE, n)
  setstep <- function(cond, k) { m <- which(isT(cond) & !dec); s[m] <<- k; dec[m] <<- TRUE }
  setstep(!has_est, 1)
  setstep(burnin, 2)
  setstep(is.na(T1raw), 3)
  setstep(T1raw < 500.0 | T1raw > 500000.0, 4)
  setstep(is.na(D), 5)
  setstep((T1raw - D) <= 0.0, 6)
  setstep(!is.na(hard) & hard == "1", 7)
  setstep(is.na(age), 8)
  setstep(age > 2.0, 9)
  s
}

# rules of the groups
rule_g02 <- function(L, L6) isT(L >= 1.10 * L6)
rule_g08 <- function(L, inwin) isT(L < 3000.0) & !inwin
rule_g09 <- function(L) isT(L >= 12000.0 & L < 20000.0)
rule_g10 <- function(L) isT(L >= 20000.0)
rule_g11 <- function(fs, g02) isT(fs == "rising") & !g02
rule_g12 <- function(u, L, g02) isT(u >= 1.10 * L) & !g02
rule_g13 <- function(D, T1) isT(D >= 0.05 * T1)
rule_g15 <- function(u, L, rho) isT(u > 1.2 * L) & isT(rho > 1.0)
rule_g16 <- function(rho) isT(rho >= 1.10)
rule_g17 <- function(T, L) isT(T > 1.2 * L)
rule_g22 <- function(rho) isT(rho <= 1.5)

EDGES7 <- c(0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 2.0)
BAND7 <- c("lt_0.9", "0.9_1.0", "1.0_1.1", "1.1_1.2", "1.2_1.3", "1.3_1.5", "1.5_2.0", "ge_2.0")
band_idx <- function(u, L) { r <- u / L; k <- numeric(length(r)); for (e in EDGES7) k <- k + (r >= e); k }
band_id <- function(u, L) BAND7[band_idx(u, L) + 1]
RBEDGES <- c(1.0, 1.05, 1.10, 1.20)
RBAND <- c("lt_1.0", "1.0_1.05", "1.05_1.10", "1.10_1.20", "ge_1.20", "fallback")
rho_band <- function(rho, valid) {
  k <- numeric(length(rho)); for (e in RBEDGES) k <- k + (rho >= e)
  ifelse(valid, RBAND[k + 1], "fallback")
}

# section 7 statistics of one row set (strings)
band_stats <- function(u, L, T1, T2) {
  r <- u / L; n <- length(r)
  rm <- med(r); h <- (1.2 + rm) / 2.0
  q1 <- T1 / L; q2 <- T2 / L
  c(fmt6(rm), fmt6(h),
    fmt6(sum(q1) / n), fmt6(med(q1)), fmt6((100.0 * sum(T1 > 1.2 * L)) / n),
    fmt6(sum(q2) / n), fmt6(med(q2)), fmt6((100.0 * sum(T2 > 1.2 * L)) / n))
}
bandef_stats <- function(u, L, T1, T2) {
  n <- length(u); q1 <- T1 / L; q2 <- T2 / L
  c(fmt6(med(u / L)), fmt6(med(q1)), fmt6((100.0 * sum(T1 > 1.2 * L)) / n),
    fmt6(med(q2)), fmt6((100.0 * sum(T2 > 1.2 * L)) / n))
}
r5_cell <- function(n, med_w, h_w) {
  if (n == 0) "blank" else if (mic(med_w) >= mic(h_w)) "at_or_above_h" else "below_h"
}

iclass <- function(lo, hi) {
  if (is.na(lo) || is.na(hi) || lo == "" || hi == "") "blank"
  else if (mic(hi) < 0) "below" else if (mic(lo) > 0) "above" else "neither"
}
lab3 <- function(cls, pos, neg) {
  if (all(cls == "below")) pos else if (any(cls == "above")) neg else "unclear"
}
r1_label <- function(cls) lab3(cls, "holds up", "does not hold up")

r3_calc <- function(n_real, o_real, n_plac, o_plac) {   # o_*: n_off of P/y1, Y1/y1, P/y2(p), Y1/y2(p)
  sh <- function(k, n) (100.0 * k) / n
  l1r <- l2r <- cr <- l1p <- l2p <- cp <- net <- NA_real_
  if (n_real > 0) { l1r <- sh(o_real[1], n_real) - sh(o_real[2], n_real); l2r <- sh(o_real[3], n_real) - sh(o_real[4], n_real); cr <- l1r - l2r }
  if (n_plac > 0) { l1p <- sh(o_plac[1], n_plac) - sh(o_plac[2], n_plac); l2p <- sh(o_plac[3], n_plac) - sh(o_plac[4], n_plac); cp <- l1p - l2p }
  if (n_real > 0 && n_plac > 0 && mic(fmt6(l1r)) > 0) net <- (cr - cp) / l1r
  cls <- if (is.na(net)) "undefined" else { m <- mic(fmt6(net)); if (m >= 500000) "creek" else if (m < 250000) "real" else "between" }
  list(l1r = l1r, l2r = l2r, cr = cr, l1p = l1p, l2p = l2p, cp = cp, net = net, class = cls)
}
r3_label <- function(cls) {
  if (any(cls == "undefined")) "not defined" else if (all(cls == "creek")) "mostly creek water"
  else if (all(cls == "real")) "mostly real" else "in between"
}
r4_conda <- function(off_hi) as.numeric(!is.na(off_hi) && off_hi != "" && mic(off_hi) < 0)
r4_condb <- function(mae_hi) as.numeric(!is.na(mae_hi) && mae_hi != "" && mic(mae_hi) < 100000)
r4_label <- function(cells) if (all(cells == 1)) "qualifies" else "does not qualify"
r5_judged <- function(nd, nt) as.numeric(nd >= 100 && nt >= 100)
r5_band_label <- function(cells, judged) {
  if (judged == 0) "not judged"
  else if (all(cells == "at_or_above_h")) "the cap holds back a number that was nearer"
  else if (all(cells == "below_h")) "the cap was nearer" else "mixed"
}
R5HB <- "the cap holds back a number that was nearer"
r5_overall <- function(labs, ids) {
  j <- labs != "not judged"
  ov <- if (!any(j)) "no band judged" else if (all(labs[j] == R5HB)) "the cap suppresses"
        else if (all(labs[j] == "the cap was nearer")) "the cap does its job" else "mixed by band"
  list(overall = ov, holds = paste(ids[labs == R5HB], collapse = ";"),
       nearer = paste(ids[labs == "the cap was nearer"], collapse = ";"),
       mixed = paste(ids[labs == "mixed"], collapse = ";"),
       notj = paste(ids[labs == "not judged"], collapse = ";"))
}
pair_pt <- function(eX, eZ) {
  n <- length(eX)
  dm <- abs(eX) - abs(eZ)
  dn <- as.numeric(abs(eX) >= 15.0) - as.numeric(abs(eZ) >= 15.0)
  c(fmt6(sum(dm) / n), fmt6((100.0 * sum(dn)) / n))
}

# bootstrap statistics for one paired row; Cc = list of draw-count vectors (one per block), Sm/So/Nj per block
boot_ci <- function(Sm, So, Nj, Cc) {
  nd <- length(Cc[[1]])
  nm <- numeric(nd); no <- numeric(nd); den <- numeric(nd)
  for (j in which(Nj > 0)) {
    cj <- Cc[[j]]
    nm <- nm + cj * Sm[j]
    no <- no + cj * So[j]
    den <- den + cj * Nj[j]
  }
  valid <- which(den > 0)
  n_valid <- length(valid); n_skip <- nd - n_valid
  out <- list(n_valid = n_valid, n_skipped = n_skip, mae_lo = NA_real_, mae_hi = NA_real_, off_lo = NA_real_, off_hi = NA_real_)
  if (n_skip <= 500 && n_valid > 0) {
    sm <- sort(nm[valid] / den[valid]); so <- sort((100.0 * no[valid]) / den[valid])
    out$mae_lo <- pctl(sm, 0.025); out$mae_hi <- pctl(sm, 0.975)
    out$off_lo <- pctl(so, 0.025); out$off_hi <- pctl(so, 0.975)
  }
  out
}

period_of <- function(s) ifelse(s < "2012-12-01T00:00:00.000Z", "burnin", ifelse(s < "2020-01-01T00:00:00.000Z", "design", "test"))
in_cut <- function(s) s >= "2020-01-01T00:00:00.000Z" & s < "2026-06-14T00:00:00.000Z"
mon_idx <- function(s, per) {
  Y <- as.numeric(substr(s, 1, 4)); M <- as.numeric(substr(s, 6, 7))
  ifelse(per == "design", (Y * 12 + M) - (2012 * 12 + 12), (Y * 12 + M) - (2020 * 12 + 1))
}

# Edwards Ferry part
lag_fn <- function(Q, top) { Qc <- pmin(pmax(Q, 1400.0), top); exp(5.268869 + (-0.352907) * log(Qc)) }
usable <- function(S) !is.na(S) & S >= 2.5 & S <= 20.0
kexp <- function(temp) ifelse(!is.na(temp) & temp <= 10.0, 2.36, 2.46)
rho_fn <- function(L, a, t, temp, EFvec, K0, top) {
  lag <- lag_fn(L, top)
  tauS1 <- t - (0.64 * lag) * 3600000.0
  tauS2 <- (t - a * 3600000.0) - lag * 3600000.0
  S1 <- Hf(EFvec, K0, tauS1); S2 <- Hf(EFvec, K0, tauS2)
  k <- kexp(temp)
  valid <- !is.na(a) & usable(S1) & usable(S2)
  rho <- ifelse(valid, (S1 / S2)^k, 1.0)
  list(lag = lag, tauS1 = tauS1, tauS2 = tauS2, S1 = S1, S2 = S2, k = k, rho = rho, valid = valid)
}
ye_cef <- function(L, u, rho) list(YE = rnd(L * rho), CEF = rnd(pmin(u, (1.2 * L) * pmax(1.0, rho))))
ice_fn <- function(temp, month) ifelse(!is.na(temp), temp <= 5.0, month %in% c(11, 12, 1, 2, 3))

capfail_row <- function(T, cef, ing) {
  n <- length(T)
  if (n == 0) return(c("0", "", "", "", ""))
  nin <- sum(ing)
  nb <- sum(ing & cef < T)
  c(fmtI(n), fmtI(nin), fmt6((100.0 * nin) / n), fmtI(nb), if (nin == 0) "" else fmt6((100.0 * nb) / nin))
}
ident_counts <- function(L, u, rho, P, Y0, YE, CEF, valid) {
  g15 <- u > 1.2 * L & rho > 1.0
  c(sum(!g15 & CEF != P), sum(!valid & YE != Y0), sum(CEF < P))
}
x04_count <- function(L, YE, CEF, YEr, CEFr) sum(L <= 12050.0 & (YEr != YE | CEFr != CEF))

# R6
CELLS12 <- character(0)
for (y in c("y1", "y2")) for (p in c("design", "test")) for (cl in c("central", "long", "short")) CELLS12 <- c(CELLS12, paste(y, p, cl, sep = "|"))
r6_label <- function(off, mae, n_design, n_test) {
  gate <- if (n_design >= 100 && n_test >= 100) "met" else "not met"
  above <- off == "above"
  ac <- CELLS12[above]
  lab <- if (gate == "not met") "too few hours"
  else if (all(off == "below") && all(mae == "below")) "holds up where it acts"
  else if (off[CELLS12 == "y2|design|central"] == "above" && off[CELLS12 == "y2|test|central"] == "above") "lets through more than it rescues"
  else if (any(above) && !any(grepl("central", ac, fixed = TRUE))) {
    hasL <- any(grepl("long", ac, fixed = TRUE)); hasS <- any(grepl("short", ac, fixed = TRUE))
    if (hasL && hasS) "unclear harm at the long and short ends" else if (hasL) "unclear harm at the long end" else "unclear harm at the short end"
  } else "unclear"
  list(gate = gate, label = lab, off_above = paste(ac, collapse = ";"),
       mae_classes = paste(sum(mae == "below"), sum(mae == "above"), sum(mae == "neither"), sum(mae == "blank"), sep = ":"))
}
r6_candidate <- function(r4lab, r6lab) if (r4lab == "qualifies" && r6lab == "holds up where it acts") "yes" else "no"

# creek split
in_ranges <- function(keys, st, en) { r <- rep(FALSE, length(keys)); for (i in seq_along(st)) r <- r | (keys >= st[i] & keys <= en[i]); r }
creek_members <- function(keys, hv, lt, sd) {
  heavy <- in_ranges(keys, hv$st, hv$en); light <- in_ranges(keys, lt$st, lt$en); sdat <- in_ranges(keys, sd$st, sd$en)
  g04 <- heavy | light | sdat
  g06 <- heavy; g07 <- light & !heavy
  list(g04 = g04, g06 = g06, g07 = g07)
}
creek_split_rows <- function(g04, g06, g07) {
  a <- sum(g04); b <- sum(g06); c3 <- sum(g04 & !g06 & !g07)
  list(rl = c(a, 0, a), heavy = c(a, b, a - b), nov = c(a - b, c3, a - b - c3))
}

# first look reader (check d)
fl_clean <- function(x) ifelse(!is.na(x) & x > 0.0, x, NA_real_)
fl_lag <- function(q) 273.0 * pmax(q, 1000.0)^(-0.394)
fl_interp <- function(vec, K0, k0, h) {
  fl <- floor(h); b <- k0 + fl; f <- h - fl
  x <- getv(vec, b - K0 + 1); y <- getv(vec, b + 1 - K0 + 1)
  ifelse(is.na(x) | is.na(y), NA_real_, x + f * (y - x))
}
fl_efi <- function(s, tc) ifelse(is.na(s), NA_real_, ifelse(!is.na(tc) & tc <= 10.0, 160.0 * s^2.36, 126.0 * s^2.46))
fl_counts <- function(lf0, tr, c3) {
  cap <- 1.2 * lf0
  loose <- c3 > (1.2 * lf0) * 1.0001
  c(n = length(lf0), above_cap = sum(tr > cap), above_c3 = sum(tr > c3), loose = sum(loose), loose_true = sum(loose & tr > 1.2 * lf0))
}

# ================================================================ (1) unit tests U01..U43
BOOT_PATH <- "../onset_correction_2026-11-25/tools/boot_uniforms.csv"
bad <- function(cond) if (isTRUE(cond)) 0L else 1L
nr <- function(a, b, tol = 1e-9) bad(!is.na(a) && !is.na(b) && abs(a - b) <= tol)
UT <- list()
ut <- function(id, nfail) { UT[[id]] <<- nfail }

# U01
{ f <- 0L
  f <- f + bad(all(rnd(c(0.5, 2.4, 2.5, -0.5, -1.5, 8.49, 8.5)) == c(1, 2, 3, 0, -1, 8, 9)))
  ut("U01_round", f) }
# U02
{ f <- 0L
  f <- f + bad(all(Kof(c("2020-01-01T00", "2012-12-01T00", "2019-12-31T23", "2026-11-09T23", "1970-01-01T00")) == c(438288, 376200, 438287, 498407, 0)))
  ut("U02_key", f) }
# U03
{ f <- 0L
  f <- f + bad(epoch_ms("2012-01-01 00:00") == 1325376000000)
  f <- f + bad(epoch_ms("1970-01-01 00:30") == 1800000)
  f <- f + bad(epoch_ms("2013-06-01T05:49:00.000Z") == 1370065740000)
  f <- f + bad(epoch_ms("2013-06-01T05:49:00.000Z") == epoch_ms("2013-06-01 05:49"))
  f <- f + bad(epoch_ms("2020-06-01T05:00:00.000Z") == 1590987600000)
  f <- f + bad(rise_to_predts("2015-06-20 12:00") == "2015-06-20T12:00:00.000Z")
  f <- f + bad(Kof(rise_to_predts("2015-06-20 12:00")) == 398556)
  ut("U03_time", f) }
# U04
{ f <- 0L
  x <- as.numeric(1:10000)
  f <- f + nr(pctl(x, 0.025), 250.975) + nr(pctl(x, 0.975), 9750.025)
  f <- f + nr(med(c(1, 2, 3, 4)), 2.5) + nr(med(c(3, 1, 2)), 2) + nr(med(c(1.25, 1.35)), 1.3, 1e-12) + nr(med(c(1.1, 1.2)), 1.15, 1e-12) + nr(med(7.0), 7.0)
  ut("U04_median_percentile", f) }
# U05
{ f <- 0L
  f <- f + bad(mic("0.500000") == 500000) + bad(mic("-0.020000") == -20000) + bad(mic("10.000000") == 10000000) + bad(mic("-1.000000") == -1000000)
  f <- f + bad(fmt6(-0.0000001) == "0.000000") + bad(mic(fmt6(-0.0000001)) == 0) + bad(mic("-0.000000") == 0)
  ut("U05_mic", f) }
# U06
{ f <- 0L
  mp <- c(1000.0, 2000.0, NA, 4000.0)   # keys 0, 3600000, (7200000 absent), 10800000
  f <- f + nr(Hf(mp, 0, 2250000), 1250) + nr(Hf(mp, 0, 1350000), 1000) + nr(Hf(mp, 0, 3150000), 1500)
  f <- f + nr(Hf(mp, 0, 1349999), 1000) + nr(Hf(mp, 0, 5400000), 2000) + nr(Hf(mp, 0, 8551000), 4000)
  f <- f + bad(is.na(Hf(mp, 0, 19350005))) + nr(Hf(mp, 0, 2250000.5), 1250.000138888889)
  f <- f + bad(all(inrange(c(500.0, 500000.0)))) + bad(!any(inrange(c(499.9, 500000.1))))
  ut("U06_reading_H", f) }
# U07
{ f <- 0L
  f <- f + nr(clock0f(1000), 5.676885120152289) + nr(clock0f(1400), 5.676885120152289) + nr(clock0f(3000), 4.205951632159436)
  f <- f + nr(clock0f(5000), 3.440066128281308) + nr(clock0f(10000), 2.6188552085600927) + nr(clock0f(20000), 1.9936833617872496) + nr(clock0f(50000), 1.9936833617872496)
  f <- f + nr(1.23 * clock0f(3000), 5.173320507556106) + nr(0.30 * clock0f(3000), 1.2617854896478307)
  ut("U07_clock", f) }
# U08
{ f <- 0L
  lf <- c(1000.0, 2000.0, NA, 4000.0); dr <- c(100.0, 120.0, 140.0, 160.0)
  y <- yard_fn(lf, 0, dr, 0, 13500000.0, 2.0)
  f <- f + nr(y$T1raw, 4000.0) + nr(y$xDR, 7724175.8241758235, 1e-6) + nr(y$D, 135.4120879120879) + nr(y$T2, 3864.587912087912)
  y <- yard_fn(lf, 0, dr, 0, 8551000.0, 4.0)
  f <- f + nr(y$T1raw, 4000.0) + nr(y$xDR, -3000648.351648353, 1e-6) + bad(is.na(y$D))
  y <- yard_fn(lf, 0, rep(4000.0, 4), 0, 13500000.0, 2.0)
  f <- f + nr(y$D, 4000.0) + nr(y$T2, 0.0) + bad(step_of(TRUE, FALSE, y$T1raw, y$D, "0", 1.0) == 6)
  y <- yard_fn(lf, 0, rep(5000.0, 4), 0, 13500000.0, 2.0)
  f <- f + nr(y$T2, -1000.0) + bad(step_of(TRUE, FALSE, y$T1raw, y$D, "0", 1.0) == 6)
  y <- yard_fn(lf, 0, dr, 0, 8551000.0, 4.0)
  f <- f + bad(step_of(TRUE, FALSE, y$T1raw, y$D, "0", 1.0) == 5)
  ut("U08_yardstick2", f) }
# U09
{ f <- 0L
  dr <- c(100.0, 120.0)
  xd <- 336.0 * 3600000.0 + 2250000.0
  f <- f + nr(placebo_fn(dr, 0, xd), 105.0) + nr(Hf(dr, 0, 2250000.0), 105.0)
  f <- f + bad(is.na(placebo_fn(c(100.0, 120.0, 140.0, 160.0), 0, 7724175.8241758235)))
  ut("U09_placebo", f) }
# U10
{ f <- 0L
  f <- f + nr(y1_fn(1000, 910, 1.0, 4.0), 1150) + nr(((1000 - 910) / 3.0) * (4.0 + 1.0), 150)
  f <- f + nr(y1_fn(1000, 1100, 1.0, 4.0), 1000) + nr(y1_fn(1000, NA, 1.0, 4.0), 1000) + nr(y1_fn(1000, 910, NA, 4.0), 1000)
  f <- f + nr(rnd(1000.4), 1000) + nr(rnd(1000.5), 1001)
  ut("U10_Y0_Y1", f) }
# U11
{ f <- 0L
  A <- numbers_fn(1500, 2600, 100, 1800, 1400, 1.0, 4.0)
  expA <- c(P = 1800, N = 2500, Y0 = 1500, Y1 = 1667, C125 = 1875, F0 = 1800, C110 = 1650, C130 = 1950, C140 = 2100, F1 = 1800)
  for (nm in names(expA)) f <- f + nr(A[[nm]], expA[[nm]])
  f <- f + nr(((1500 - 1400) / 3.0) * (4.0 + 1.0), 166.66666666666669)
  B <- numbers_fn(1500, 1500, 100, 1400, 1300, 1.0, 4.0)
  expB <- c(N = 1400, Y0 = 1500, Y1 = 1833, C125 = 1400, F0 = 1500, C110 = 1400, C130 = 1400, C140 = 1400, F1 = 1833)
  for (nm in names(expB)) f <- f + nr(B[[nm]], expB[[nm]])
  C <- numbers_fn(1500, 1700.5, 0.0, 1701, NA, 1.0, 4.0)
  expC <- c(N = 1701, Y0 = 1500, Y1 = 1500, C125 = 1701, F0 = 1701, C110 = 1650, C130 = 1701, C140 = 1701, F1 = 1701)
  for (nm in names(expC)) f <- f + nr(C[[nm]], expC[[nm]])
  f <- f + bad(capped_fn(2500, 1500)) + bad(!capped_fn(1700.5, 1500)) + bad(!capped_fn(1800, 1500))
  ut("U11_numbers", f) }
# U12
{ f <- 0L
  f <- f + bad(err_fn(850, 1000) == -15) + bad(err_fn(1150, 1000) == 15) + bad(err_fn(900, 1000) == -10) + bad(err_fn(1100, 1000) == 10)
  f <- f + bad(err_fn(750, 1000) == -25) + bad(err_fn(1250, 1000) == 25) + bad(err_fn(910, 1000) == -9)
  f <- f + bad(err_fn(850, 1000) <= -15.0 && abs(err_fn(850, 1000)) >= 15.0) + bad(err_fn(1150, 1000) >= 15.0)
  f <- f + bad(!(err_fn(900, 1000) <= -15.0) && err_fn(900, 1000) <= -10.0)
  ut("U12_error", f) }
# U13
{ f <- 0L
  f <- f + bad(!rule_g02(110.0, 100.0)) + bad(rule_g02(111.0, 100.0)) + bad(!rule_g02(100.0, NA_real_))
  f <- f + bad(!rule_g12(110.0, 100.0, FALSE)) + bad(rule_g12(110.5, 100.0, FALSE)) + bad(!rule_g12(110.5, 100.0, TRUE))
  f <- f + bad(rule_g13(5.0, 100.0)) + bad(!rule_g13(4.999, 100.0))
  f <- f + bad(rule_g08(2999.0, FALSE)) + bad(!rule_g08(3000.0, FALSE)) + bad(!rule_g08(2999.0, TRUE))
  f <- f + bad(rule_g09(12000.0) && !rule_g10(12000.0)) + bad(rule_g09(19999.0)) + bad(rule_g10(20000.0) && !rule_g09(20000.0)) + bad(!rule_g09(11999.9) && !rule_g10(11999.9))
  f <- f + bad(all(step_of(rep(TRUE, 3), rep(FALSE, 3), rep(4000.0, 3), rep(135.4, 3), rep("0", 3), c(2.0, 2.000001, NA)) == c(0, 9, 8)))
  f <- f + bad(rule_g11("rising", FALSE)) + bad(!rule_g11("steady", FALSE))
  ut("U13_groups", f) }
# U14
{ f <- 0L
  uu <- c(800, 900, 1080, 1000, 1099.9, 1100, 1199, 1200, 1320, 1300, 1500, 1950.5, 2000)
  LL <- c(1000, 1000, 1200, 1000, 1000, 1000, 1000, 1000, 1100, 1000, 1000, 1000, 1000)
  ex <- c("lt_0.9", "0.9_1.0", "0.9_1.0", "1.0_1.1", "1.0_1.1", "1.1_1.2", "1.1_1.2", "1.2_1.3", "1.2_1.3", "1.3_1.5", "1.5_2.0", "1.5_2.0", "ge_2.0")
  f <- f + bad(all(band_id(uu, LL) == ex))
  ut("U14_bands", f) }
# U15
{ f <- 0L
  bs <- band_stats(c(1250, 1350), c(1000, 1000), c(1300, 1400), c(1100, 1200))
  f <- f + bad(bs[1] == "1.300000") + bad(bs[2] == "1.250000") + bad(bs[3] == "1.350000") + bad(bs[4] == "1.350000") + bad(bs[6] == "1.150000") + bad(bs[7] == "1.150000")
  bs2 <- band_stats(c(1250, 1350), c(1000, 1000), c(1200, 1201), c(1200, 1201))
  f <- f + bad(bs2[5] == "50.000000")
  f <- f + bad(r5_cell(2, "1.350000", "1.250000") == "at_or_above_h") + bad(r5_cell(2, "1.150000", "1.250000") == "below_h") + bad(r5_cell(2, "1.250000", "1.250000") == "at_or_above_h") + bad(r5_cell(0, "", "") == "blank")
  ut("U15_band_stats", f) }
# U16
{ f <- 0L
  f <- f + bad(iclass("-0.300000", "-0.100000") == "below") + bad(iclass("0.100000", "0.300000") == "above") + bad(iclass("-0.100000", "0.200000") == "neither")
  f <- f + bad(iclass("-0.200000", "0.000000") == "neither") + bad(iclass("-0.200000", "-0.000000") == "neither") + bad(iclass("0.000000", "0.200000") == "neither")
  f <- f + bad(iclass("", "0.200000") == "blank") + bad(iclass("0.000001", "0.200000") == "above") + bad(iclass("-0.200000", "-0.000001") == "below")
  ut("U16_interval_class", f) }
# U17
{ f <- 0L
  b6 <- rep("below", 6)
  f <- f + bad(r1_label(b6) == "holds up") + bad(r1_label(c(rep("below", 5), "neither")) == "unclear") + bad(r1_label(c(rep("below", 5), "above")) == "does not hold up")
  f <- f + bad(r1_label(c(rep("below", 5), "blank")) == "unclear") + bad(r1_label(c("above", "blank", rep("below", 4))) == "does not hold up") + bad(r1_label(rep("neither", 6)) == "unclear")
  ut("U17_R1_label", f) }
# U18
{ f <- 0L
  c1 <- r3_calc(200, c(60, 40, 70, 62), 200, c(60, 40, 68, 52))
  f <- f + nr(c1$l1r, 10) + nr(c1$l2r, 4) + nr(c1$cr, 6) + nr(c1$l1p, 10) + nr(c1$l2p, 8) + nr(c1$cp, 2) + nr(c1$net, 0.4) + bad(c1$class == "between")
  c2 <- r3_calc(200, c(60, 40, 70, 62), 200, c(60, 40, 68, 50))
  f <- f + nr(c2$l2p, 9) + nr(c2$cp, 1) + nr(c2$net, 0.5) + bad(c2$class == "creek")
  c3 <- r3_calc(200, c(60, 40, 70, 62), 200, c(60, 40, 68, 56))
  f <- f + nr(c3$cp, 4) + nr(c3$net, 0.2) + bad(c3$class == "real")
  c4 <- r3_calc(200, c(40, 40, 70, 62), 200, c(60, 40, 68, 52))
  f <- f + bad(is.na(c4$net)) + bad(c4$class == "undefined")
  f <- f + bad(r3_label(rep("creek", 6)) == "mostly creek water") + bad(r3_label(rep("real", 6)) == "mostly real")
  f <- f + bad(r3_label(c(rep("creek", 5), "real")) == "in between") + bad(r3_label(c(rep("creek", 5), "undefined")) == "not defined")
  f <- f + bad(r3_label(c(rep("between", 5), "creek")) == "in between")
  ut("U18_R3", f) }
# U19
{ f <- 0L
  f <- f + bad(r4_conda("-0.010000") == 1) + bad(r4_conda("0.000000") == 0) + bad(r4_conda("-0.000000") == 0) + bad(r4_conda("") == 0)
  f <- f + bad(r4_condb("0.099999") == 1) + bad(r4_condb("0.100000") == 0) + bad(r4_condb("-0.500000") == 1) + bad(r4_condb("") == 0)
  f <- f + bad(r4_label(rep(1, 12)) == "qualifies") + bad(r4_label(c(rep(1, 11), 0)) == "does not qualify")
  ut("U19_R4", f) }
# U20
{ f <- 0L
  a12 <- rep("at_or_above_h", 12); b12 <- rep("below_h", 12)
  f <- f + bad(r5_band_label(a12, 1) == R5HB) + bad(r5_band_label(b12, 1) == "the cap was nearer")
  f <- f + bad(r5_band_label(c(rep("at_or_above_h", 11), "below_h"), 1) == "mixed") + bad(r5_band_label(c(rep("at_or_above_h", 11), "blank"), 1) == "mixed") + bad(r5_band_label(a12, 0) == "not judged")
  ids <- c("1.2_1.3", "1.3_1.5", "1.5_2.0", "ge_2.0")
  o <- r5_overall(c(R5HB, R5HB, "not judged", "not judged"), ids)
  f <- f + bad(o$overall == "the cap suppresses") + bad(o$holds == "1.2_1.3;1.3_1.5")
  o <- r5_overall(c("the cap was nearer", "the cap was nearer", "not judged", "not judged"), ids)
  f <- f + bad(o$overall == "the cap does its job")
  o <- r5_overall(c(R5HB, "the cap was nearer", "not judged", "not judged"), ids)
  f <- f + bad(o$overall == "mixed by band")
  o <- r5_overall(c(R5HB, "mixed", "not judged", "not judged"), ids)
  f <- f + bad(o$overall == "mixed by band")
  o <- r5_overall(rep("not judged", 4), ids)
  f <- f + bad(o$overall == "no band judged")
  f <- f + bad(r5_judged(100, 100) == 1) + bad(r5_judged(100, 99) == 0)
  ut("U20_R5_label", f) }
# U21
{ f <- 0L
  p1 <- pair_pt(c(-10.0, 20.0), c(-20.0, 5.0))
  f <- f + bad(p1[1] == "2.500000") + bad(p1[2] == "0.000000")
  p2 <- pair_pt(c(-10.0, -10.0), c(-20.0, -20.0))
  f <- f + bad(p2[1] == "-10.000000") + bad(p2[2] == "-100.000000")
  ut("U21_paired", f) }
# U22
{ f <- 0L
  r <- boot_ci(c(1.0, 3.0), c(0, 0), c(1, 1), list(c(2, 1, 0), c(0, 1, 2)))
  f <- f + bad(fmt6(r$mae_lo) == "1.050000") + bad(fmt6(r$mae_hi) == "2.950000") + bad(r$n_valid == 3)
  r <- boot_ci(c(0.0, 5.0), c(0, 0), c(0, 1), list(c(2, 1), c(0, 1)))
  f <- f + bad(r$n_skipped == 1) + bad(fmt6(r$mae_lo) == "5.000000") + bad(fmt6(r$mae_hi) == "5.000000")
  ut("U22_bootstrap", f) }
# U23
{ f <- 0L
  f <- f + bad((0 * 85) %/% 1e12 == 0) + bad((999999999999 * 85) %/% 1e12 == 84) + bad((0 * 83) %/% 1e12 == 0) + bad((999999999999 * 83) %/% 1e12 == 82) + bad((500000000000 * 7) %/% 1e12 == 3)
  bl <- readLines(BOOT_PATH, n = 2); fc <- strsplit(bl[2], ",", fixed = TRUE)[[1]][1]
  f <- f + bad(fc == "343638232196") + bad((as.numeric(fc) * 85) %/% 1e12 == 29) + bad((as.numeric(fc) * 83) %/% 1e12 == 28)
  ut("U23_boot_index", f) }
# U24
{ f <- 0L
  f <- f + bad(period_of("2019-12-31T23:00:00.000Z") == "design") + bad(period_of("2020-01-01T00:00:00.000Z") == "test")
  f <- f + bad(period_of("2012-11-30T23:00:00.000Z") == "burnin") + bad(period_of("2012-12-01T00:00:00.000Z") == "design")
  f <- f + bad(period_of("2026-06-13T23:00:00.000Z") == "test" && in_cut("2026-06-13T23:00:00.000Z"))
  f <- f + bad(period_of("2026-06-14T00:00:00.000Z") == "test" && !in_cut("2026-06-14T00:00:00.000Z"))
  f <- f + bad(mon_idx("2012-12-01T00:00:00.000Z", "design") == 0) + bad(mon_idx("2019-12-31T23:00:00.000Z", "design") == 84)
  f <- f + bad(mon_idx("2020-01-01T00:00:00.000Z", "test") == 0) + bad(mon_idx("2026-11-09T23:00:00.000Z", "test") == 82)
  ut("U24_periods", f) }
# U25
{ f <- 0L
  f <- f + bad(fmt6(-0.0000001) == "0.000000") + bad(fmt6(2.5) == "2.500000") + bad(fmt6(1.2749999999999999) == "1.275000")
  f <- f + bad(fmt6(100.0 * 1 / 3) == "33.333333") + bad(fmt6(100.0 * 2 / 3) == "66.666667") + bad(fmtI(3) == "3") + bad(fmt6(NA_real_) == "")
  ut("U25_format", f) }
# U26
{ f <- 0L
  ex <- function(has, burn, T1, D, hard, age) step_of(has, burn, T1, D, hard, age)
  f <- f + bad(ex(FALSE, FALSE, NA_real_, NA_real_, "0", 1.0) == 1)
  f <- f + bad(ex(TRUE, FALSE, 499.9, NA_real_, "0", 1.0) == 4)
  f <- f + bad(ex(TRUE, FALSE, 4000.0, NA_real_, "0", 1.0) == 5)
  f <- f + bad(ex(TRUE, FALSE, 4000.0, 4000.0, "0", 1.0) == 6)
  f <- f + bad(ex(TRUE, FALSE, 4000.0, 135.4, "1", 1.0) == 7)
  f <- f + bad(ex(TRUE, FALSE, 4000.0, 135.4, "0", NA_real_) == 8)
  f <- f + bad(ex(TRUE, FALSE, 4000.0, 135.4, "0", 2.5) == 9)
  f <- f + bad(ex(TRUE, FALSE, 4000.0, 135.4, "0", 2.0) == 0)
  ut("U26_accounting", f) }
# U27
{ f <- 0L
  f <- f + nr(lag_fn(1000.0, 12050.0), 15.0643405828, 1e-9) + nr(lag_fn(1400.0, 12050.0), 15.0643405828, 1e-9) + nr(lag_fn(3000.0, 12050.0), 11.5117222328, 1e-9) + nr(lag_fn(6000.0, 12050.0), 9.0137334102, 1e-9)
  f <- f + nr(lag_fn(12050.0, 12050.0), 7.0474472977, 1e-9) + nr(lag_fn(20000.0, 12050.0), 7.0474472977, 1e-9) + nr(lag_fn(50000.0, 12050.0), 7.0474472977, 1e-9)
  f <- f + nr(lag_fn(12050.0, 20000.0), 7.0474472977, 1e-9) + nr(lag_fn(20000.0, 20000.0), 5.8935522733, 1e-9) + nr(lag_fn(50000.0, 20000.0), 5.8935522733, 1e-9)
  ut("U27_lagE", f) }
# toy EF map for U28 / U30
EFtoy <- function(drop = integer(0)) { v <- 4.0 + 0.1 * (0:60); v[drop + 1] <- NA; v }
# U28
{ f <- 0L
  f <- f + bad(usable(2.5)) + bad(!usable(2.4999999)) + bad(usable(20.0)) + bad(!usable(20.0000001)) + bad(!usable(NA_real_))
  tt <- 172800000.0
  r <- rho_fn(3000.0, 1.0, tt, NA_real_, EFtoy(), 0, 12050.0)
  f <- f + nr(r$lag, 11.5117222328, 1e-9) + nr(r$tauS1, 146276991.9755945, 1e-6) + nr(r$S1, 8.0257497771, 1e-9) + nr(r$tauS2, 127757799.9618664, 1e-6) + nr(r$S2, 7.5113277767, 1e-9)
  r <- rho_fn(3000.0, 1.0, tt, NA_real_, EFtoy(36), 0, 12050.0)
  f <- f + nr(r$S2, 7.5, 1e-9)
  r <- rho_fn(3000.0, 1.0, tt, NA_real_, EFtoy(35), 0, 12050.0)
  f <- f + nr(r$S2, 7.6, 1e-9)
  r <- rho_fn(3000.0, 1.0, tt, NA_real_, EFtoy(20:36), 0, 12050.0)
  f <- f + bad(is.na(r$S2))
  ut("U28_stage_read", f) }
# U29
{ f <- 0L
  f <- f + bad(kexp(10.0) == 2.36) + bad(kexp(10.0000001) == 2.46) + bad(kexp(NA_real_) == 2.46) + bad(kexp(0.0) == 2.36) + bad(kexp(-0.1) == 2.36) + bad(kexp(24.9) == 2.46)
  ut("U29_k_law", f) }
# U30
{ f <- 0L
  tt <- 172800000.0; m0 <- EFtoy()
  chk30 <- function(L, a, temp, em, em2) {
    r <- rho_fn(L, a, tt, temp, m0, 0, 12050.0); r2 <- rho_fn(L, a, tt, temp, m0, 0, 20000.0)
    nr(r$rho, em) + nr(r2$rho, em2) + bad(r$valid)
  }
  f <- f + chk30(3000.0, 1.0, NA_real_, 1.1769865432, 1.1769865432)
  f <- f + chk30(3000.0, 1.0, 10.0, 1.1692156164, 1.1692156164)
  f <- f + chk30(3000.0, 1.0, 10.5, 1.1769865432, 1.1769865432)
  f <- f + chk30(3000.0, 2.0, NA_real_, 1.2164391868, 1.2164391868)
  f <- f + chk30(20000.0, 1.0, NA_real_, 1.1129145352, 1.0978227809)
  f <- f + chk30(500.0, 1.0, NA_real_, 1.2354701274, 1.2354701274)
  f <- f + nr(rho_fn(3000.0, 1.0, tt, NA_real_, EFtoy(36), 0, 12050.0)$rho, 1.1813644721)
  f <- f + nr(rho_fn(3000.0, 1.0, tt, NA_real_, EFtoy(35), 0, 12050.0)$rho, 1.1434921218)
  r <- rho_fn(3000.0, 1.0, tt, NA_real_, EFtoy(20:36), 0, 12050.0)
  f <- f + bad(!r$valid && r$rho == 1.0)
  r <- rho_fn(3000.0, NA_real_, tt, NA_real_, m0, 0, 12050.0)
  f <- f + bad(!r$valid && r$rho == 1.0)
  cst <- function(v) rho_fn(3000.0, 1.0, tt, NA_real_, rep(v, 61), 0, 12050.0)
  r <- cst(20.0); f <- f + bad(r$valid && r$rho == 1.0)
  r <- cst(20.0000001); f <- f + bad(!r$valid && r$rho == 1.0)
  r <- cst(2.5); f <- f + bad(r$valid)
  r <- cst(2.4999999); f <- f + bad(!r$valid)
  r <- cst(19.0); f <- f + bad(r$valid && r$rho == 1.0)
  ut("U30_rho", f) }
# U31
{ f <- 0L
  chk31 <- function(L, u, rho, ye, cef) { r <- ye_cef(L, u, rho); bad(r$YE == ye && r$CEF == cef) }
  f <- f + chk31(1500.0, 2500.0, 1.1, 1650, 1980) + chk31(1500.0, 2500.0, 0.9, 1350, 1800) + chk31(1500.0, 1700.5, 1.3, 1950, 1701)
  f <- f + chk31(1500.0, 2500.0, 1.0, 1500, 1800) + chk31(1500.0, 1800.0, 1.5, 2250, 1800) + chk31(1000.0, 2000.0, 3.0, 3000, 2000) + chk31(1000.0, 1300.0, 2.0, 2000, 1300)
  f <- f + bad(sprintf("%.17g", 1500.0 * 1.1) == "1650.0000000000002") + bad(sprintf("%.17g", (1.2 * 1500.0) * 1.1) == "1980.0000000000002")
  ut("U31_ye_cef", f) }
# U32
{ f <- 0L
  f <- f + bad(rule_g15(1800.5, 1500.0, 1.0000001)) + bad(!rule_g15(1800.0, 1500.0, 1.5)) + bad(!rule_g15(1800.5, 1500.0, 1.0)) + bad(!rule_g15(1800.5, 1500.0, 0.99)) + bad(rule_g15(1200.5, 1000.0, 1.2))
  f <- f + bad(rule_g16(1.10)) + bad(!rule_g16(1.0999999)) + bad(!rule_g16(1.0))
  f <- f + bad(rule_g22(1.5)) + bad(!rule_g22(1.5000001)) + bad(rule_g22(1.0))
  f <- f + bad(!rule_g17(1200.0, 1000.0)) + bad(rule_g17(1200.5, 1000.0)) + bad(!rule_g17(1199.9, 1000.0))
  g15 <- c(TRUE, TRUE); g02 <- c(TRUE, FALSE)
  g18 <- g15 & g02; g19 <- g15 & !g02
  f <- f + bad(g18[1] && !g19[1]) + bad(g19[2] && !g18[2])
  valid <- c(TRUE, FALSE); f <- f + bad(valid[1] && !valid[2])
  v21 <- c(TRUE, TRUE, FALSE) & c(TRUE, FALSE, TRUE); f <- f + bad(v21[1] && !v21[2] && !v21[3])
  ut("U32_groups_ef", f) }
# U33
{ f <- 0L
  rr <- c(0.9999999, 1.0, 1.0499999, 1.05, 1.0999999, 1.10, 1.1999999, 1.20, 3.0, 1.0)
  vv <- c(rep(TRUE, 9), FALSE)
  ex <- c("lt_1.0", "1.0_1.05", "1.0_1.05", "1.05_1.10", "1.05_1.10", "1.10_1.20", "1.10_1.20", "ge_1.20", "ge_1.20", "fallback")
  f <- f + bad(all(rho_band(rr, vv) == ex))
  bs <- bandef_stats(c(1250, 1350), c(1000, 1000), c(1300, 1400), c(1200, 1201))
  f <- f + bad(bs[1] == "1.300000") + bad(bs[2] == "1.350000") + bad(bs[5] == "50.000000") + bad(bs[3] == "100.000000")
  bs <- bandef_stats(c(1250, 1350), c(1000, 1000), c(1200, 1201), c(1200, 1201))
  f <- f + bad(bs[3] == "50.000000")
  ut("U33_rho_bands", f) }
# U34
{ f <- 0L
  f <- f + bad(ice_fn(5.0, 7)) + bad(!ice_fn(5.0000001, 12)) + bad(ice_fn(-3.0, 7))
  for (m in c(11, 12, 1, 2, 3)) f <- f + bad(ice_fn(NA_real_, m))
  for (m in c(4, 10, 7)) f <- f + bad(!ice_fn(NA_real_, m))
  f <- f + bad(!ice_fn(12.0, 12))
  ut("U34_ice", f) }
# U35
{ f <- 0L
  p1 <- pair_pt(c(-20.0, 5.0), c(-10.0, 20.0))
  f <- f + bad(p1[1] == "-2.500000") + bad(p1[2] == "0.000000")
  p2 <- pair_pt(c(-5.0, -5.0), c(-20.0, -20.0))
  f <- f + bad(p2[1] == "-15.000000") + bad(p2[2] == "-100.000000")
  f <- f + nr(abs(16.0) - abs(5.0), 11.0) + nr(as.numeric(abs(16.0) >= 15.0) - as.numeric(abs(5.0) >= 15.0), 1)
  f <- f + bad(all(abs(c(-20.0, 5.0)) - abs(c(-10.0, 20.0)) == c(10.0, -15.0)))
  ut("U35_pairs", f) }
# U36
{ f <- 0L
  f <- f + bad(r4_conda("-0.010000") == 1) + bad(r4_conda("0.000000") == 0) + bad(r4_conda("") == 0)
  f <- f + bad(r4_condb("0.099999") == 1) + bad(r4_condb("0.100000") == 0) + bad(r4_condb("") == 0)
  f <- f + bad(r4_label(rep(1, 12)) == "qualifies") + bad(r4_label(c(rep(1, 11), 0)) == "does not qualify")
  k3 <- function(l) sum(l == "qualifies")
  f <- f + bad(k3(c("qualifies", "qualifies", "does not qualify")) == 2) + bad(k3(rep("does not qualify", 3)) == 0) + bad(k3(rep("qualifies", 3)) == 3)
  ut("U36_R4_CEF", f) }
# U37
{ f <- 0L
  below <- setNames(rep("below", 12), CELLS12)
  mk <- function(off = below, mae = below, nd = 150, nt = 150) r6_label(off, mae, nd, nt)
  r <- mk(); f <- f + bad(r$label == "holds up where it acts" && r$off_above == "" && r$mae_classes == "12:0:0:0")
  m <- below; m["y1|test|short"] <- "neither"; r <- mk(mae = m); f <- f + bad(r$label == "unclear" && r$mae_classes == "11:0:1:0")
  o <- below; o["y2|design|central"] <- "above"; o["y2|test|central"] <- "above"; r <- mk(off = o)
  f <- f + bad(r$label == "lets through more than it rescues" && r$off_above == "y2|design|central;y2|test|central")
  o <- below; o["y2|design|central"] <- "above"; o["y1|test|long"] <- "above"; r <- mk(off = o)
  f <- f + bad(r$label == "unclear" && r$off_above == "y1|test|long;y2|design|central")
  o <- below; o["y2|design|long"] <- "above"; o["y1|test|short"] <- "above"; r <- mk(off = o)
  f <- f + bad(r$label == "unclear harm at the long and short ends" && r$off_above == "y1|test|short;y2|design|long")
  o <- below; o["y1|design|long"] <- "above"; r <- mk(off = o); f <- f + bad(r$label == "unclear harm at the long end")
  o <- below; o["y2|test|short"] <- "above"; r <- mk(off = o); f <- f + bad(r$label == "unclear harm at the short end")
  o <- below; o["y1|design|short"] <- "blank"; r <- mk(off = o); f <- f + bad(r$label == "unclear")
  r <- mk(nd = 99, nt = 150); f <- f + bad(r$label == "too few hours" && r$gate == "not met")
  r <- mk(nd = 100, nt = 100); f <- f + bad(r$gate == "met")
  r <- mk(mae = setNames(rep("above", 12), CELLS12)); f <- f + bad(r$label == "unclear" && r$mae_classes == "0:12:0:0")
  m <- below; m[1:10] <- "below"; m[11] <- "above"; m[12] <- "neither"; r <- mk(mae = m); f <- f + bad(r$mae_classes == "10:1:1:0")
  ut("U37_R6", f) }
# U38
{ f <- 0L
  chkr7 <- function(pos, neg) {
    bad(lab3(rep("below", 6), pos, neg) == pos) + bad(lab3(c(rep("below", 5), "above"), pos, neg) == neg) +
      bad(lab3(c(rep("below", 5), "neither"), pos, neg) == "unclear") + bad(lab3(c(rep("below", 5), "blank"), pos, neg) == "unclear") +
      bad(lab3(c("above", "blank", rep("below", 4)), pos, neg) == neg) + bad(lab3(rep("neither", 6), pos, neg) == "unclear")
  }
  f <- f + chkr7("holds up", "does not hold up") + chkr7("beats Little Falls now", "does not beat Little Falls now") + chkr7("Edwards Ferry adds", "Edwards Ferry does not add")
  ut("U38_R7_label", f) }
# U39
{ f <- 0L
  keys <- c(12, 18, 22, 28, 35, 50)
  cm <- creek_members(keys, list(st = 10, en = 20), list(st = 15, en = 30), list(st = 25, en = 40))
  f <- f + bad(all(cm$g06 == c(TRUE, TRUE, FALSE, FALSE, FALSE, FALSE)))
  f <- f + bad(all(cm$g07 == c(FALSE, FALSE, TRUE, TRUE, FALSE, FALSE)))
  f <- f + bad(all(cm$g04 == c(TRUE, TRUE, TRUE, TRUE, TRUE, FALSE)))
  sel <- keys != 50
  rw <- creek_split_rows(cm$g04[sel], cm$g06[sel], cm$g07[sel])
  f <- f + bad(all(rw$rl == c(5, 0, 5)) && all(rw$heavy == c(5, 2, 3)) && all(rw$nov == c(3, 1, 2)))
  ut("U39_creek_split", f) }
# U40
{ f <- 0L
  r <- capfail_row(c(1500, 1500, 1500, 1500), c(1400, 1500, 1600, 1000), c(TRUE, TRUE, FALSE, FALSE))
  f <- f + bad(r[1] == "4" && r[2] == "2" && r[3] == "50.000000" && r[4] == "1" && r[5] == "50.000000")
  r <- capfail_row(c(1500, 1500), c(1600, 1000), c(FALSE, FALSE))
  f <- f + bad(r[2] == "0" && r[3] == "0.000000" && r[4] == "0" && r[5] == "")
  r <- capfail_row(numeric(0), numeric(0), logical(0))
  f <- f + bad(all(r == c("0", "", "", "", "")))
  ut("U40_cap_failed", f) }
# U41
{ f <- 0L
  L <- rep(1500.0, 4); u <- c(2500.0, 1700.5, 1700.5, 2500.0); rho <- c(1.1, 1.0, 1.3, 1.1)
  P <- c(1800, 1701, 1701, 1800); Y0 <- rep(1500, 4); YE <- c(1650, 1501, 1950, 1650); CEF <- c(1980, 1701, 1702, 1799)
  valid <- c(TRUE, FALSE, TRUE, TRUE)
  f <- f + bad(all(ident_counts(L, u, rho, P, Y0, YE, CEF, valid) == c(1, 1, 1)))
  f <- f + bad(all(ident_counts(L[1], u[1], rho[1], P[1], Y0[1], YE[1], CEF[1], valid[1]) == c(0, 0, 0)))
  f <- f + bad(x04_count(10000.0, 2000, 1800, 2000, 1800) == 0) + bad(x04_count(10000.0, 2000, 1800, 2001, 1800) == 1) + bad(x04_count(13000.0, 2000, 1800, 2001, 1800) == 0)
  ut("U41_identities", f) }
# U42
{ f <- 0L
  f <- f + nr(fl_lag(500.0), 17.9540589598, 1e-9) + nr(fl_lag(1000.0), 17.9540589598, 1e-9) + nr(fl_lag(3000.0), 11.6460023305, 1e-9) + nr(fl_lag(50000.0), 3.8438679994, 1e-9)
  v <- c(1000.0, 2000.0)   # keys 10, 11
  f <- f + nr(fl_interp(v, 10, 11, -0.5), 1500.0) + nr(fl_interp(v, 10, 11, -0.6), 1400.0, 1e-9)
  f <- f + bad(is.na(fl_interp(c(NA, 2000.0), 10, 11, -0.5))) + bad(is.na(fl_interp(c(1000.0, NA), 10, 11, -0.5)))
  f <- f + bad(is.na(fl_clean(0.0))) + bad(is.na(fl_clean(-1.0))) + bad(is.na(fl_clean(NA_real_))) + bad(!is.na(fl_clean(0.1)))
  f <- f + nr(fl_efi(5.0, 10.0), 7139.8517269065, 1e-9) + nr(fl_efi(5.0, 10.0000001), 6604.4515077955, 1e-9) + nr(fl_efi(5.0, NA_real_), 6604.4515077955, 1e-9) + nr(fl_efi(5.0, fl_clean(0.0)), 6604.4515077955, 1e-9)
  ct <- fl_counts(rep(1000.0, 3), c(1300.0, 1500.0, 1100.0), c(1400.0, 1400.0, 1200.0))
  f <- f + bad(all(ct == c(3, 2, 1, 2, 2)))
  ut("U42_first_look_reader", f) }
# U43
{ f <- 0L
  f <- f + bad(r6_candidate("qualifies", "holds up where it acts") == "yes") + bad(r6_candidate("qualifies", "unclear") == "no") + bad(r6_candidate("qualifies", "lets through more than it rescues") == "no")
  f <- f + bad(r6_candidate("qualifies", "unclear harm at the long end") == "no") + bad(r6_candidate("qualifies", "too few hours") == "no") + bad(r6_candidate("does not qualify", "holds up where it acts") == "no")
  ut("U43_R6_candidate", f) }

for (id in names(UT)) chk_add("U", id, "0", sprintf("%d", UT[[id]]), if (UT[[id]] == 0) "P" else "F")
msg("unit tests done: ", sum(unlist(UT) == 0), " of ", length(UT), " pass")
chk_gate("U")

# ================================================================ (2) file checks, reading
P_OLD <- "../onset_correction_2026-11-25/replay_L/shadow_L.csv"
P_NEW <- "../clock_build_2026-11-27/replay_NEW/shadow_L.csv"
P_HOUR <- "../rising-limb-travel-backtest/hourly_backtest_data_v39.csv"
P_DRH <- "../clock_study_2026-11-27/data/difficult_run_hourly.csv"
P_UNITS <- "../clock_study_2026-11-27/py/units.csv"
P_EVENTS <- "../rising-limb-travel-backtest/rising_limb_events_python_v39.csv"
P_B5 <- "../creek_look_2026-11-27/py/B5_rises.csv"
SHA <- list(
  list("S01_sha_shadow_OLD", P_OLD, 109952178, "dcc63931841b537a834962b9a7c60e6edfd3b72b8bd491b43af89bbba0ba5aba"),
  list("S02_sha_shadow_NEW", P_NEW, 113025453, "e0111ffcae8ffe135921fccc5db9a26e5d49e12ef9230f43b23dab489fdb9cc3"),
  list("S03_sha_hourly", P_HOUR, 10133893, "d1d3f6a515d0c90c1e0bc1b075c6b53977d34aa82e704e163b449785259c8c4f"),
  list("S04_sha_drh", P_DRH, 2879671, "fc35a7fc5440823b04cfb287e52d212cc48eef6e7b69489ec8901f1cea17f4e0"),
  list("S05_sha_units", P_UNITS, 27619, "9f912c545d4645b870749a1169dc82a8b08984e412d863a74fd368738040b883"),
  list("S06_sha_events", P_EVENTS, 24205, "978c6c2f98a522ad98ff54cd3f172df534ed2a4c552a29490739ba0f5d7cac44"),
  list("S07_sha_boot", BOOT_PATH, 13000392, "71d75af9b10c1ba4d3d9492f0e07d17497a35e01d3568d9b3ed8ab8fe528d515"),
  list("S08_sha_b5", P_B5, 67646, "505159761cafe2dc44f06649f981e2e8235fce50b76d1af566d9c592bffc4002"))
for (s in SHA) {
  got <- paste0(unname(tools::sha256sum(s[[2]])), ":", sprintf("%.0f", file.size(s[[2]])))
  ex <- paste0(s[[4]], ":", sprintf("%.0f", s[[3]]))
  chk_add("S", s[[1]], ex, got, if (got == ex) "P" else "F")
}
chk_gate("S")
msg("sha checks pass")

rd_lines <- function(p) {
  x <- readLines(p, warn = FALSE); x <- sub("\r$", "", x)
  while (length(x) > 0 && x[length(x)] == "") x <- x[-length(x)]
  x
}
fields <- function(lines, nf) {   # split with sentinel; returns matrix nrow x nf (pad/truncate if a line is malformed) and count of bad lines
  parts <- strsplit(paste0(lines, "|"), ",", fixed = TRUE)
  nfv <- lengths(parts)
  nbad <- sum(nfv != nf)
  if (nbad == 0) {
    m <- matrix(unlist(parts, use.names = FALSE), ncol = nf, byrow = TRUE)
  } else {
    m <- matrix(NA_character_, length(parts), nf)
    for (i in seq_along(parts)) { p <- parts[[i]]; k <- min(nf, length(p)); m[i, seq_len(k)] <- p[seq_len(k)] }
  }
  if (nbad == 0 && nf > 0) m[, nf] <- substr(m[, nf], 1, nchar(m[, nf]) - 1)
  list(m = m, nbad = nbad)
}
read_cols <- function(path, keep) {
  hdr <- strsplit(readLines(path, n = 1, warn = FALSE), ",", fixed = TRUE)[[1]]
  cc <- rep("NULL", length(hdr)); names(cc) <- hdr
  cc[names(cc) %in% keep] <- "character"
  read.csv(path, header = TRUE, colClasses = cc, quote = "", comment.char = "", na.strings = character(0),
           stringsAsFactors = FALSE, check.names = FALSE)
}
KEEP_O <- c("predTs", "predictedCFS", "rawUnc", "corrUsed", "lfCap", "age_lf_h", "flowState", "truthDependentHard", "tempC")
KEEP_N <- c("predTs", "predictedCFS", "truthDependentHard", "clockQ")
msg("reading shadow_OLD")
O <- read_cols(P_OLD, KEEP_O)
msg("reading shadow_NEW")
NW <- read_cols(P_NEW, KEEP_N)
hdrO <- strsplit(readLines(P_OLD, n = 1, warn = FALSE), ",", fixed = TRUE)[[1]]
hdrN <- strsplit(readLines(P_NEW, n = 1, warn = FALSE), ",", fixed = TRUE)[[1]]
msg("counting fields")
cfO <- count.fields(P_OLD, sep = ",", quote = "", comment.char = "", blank.lines.skip = FALSE)
cfN <- count.fields(P_NEW, sep = ",", quote = "", comment.char = "", blank.lines.skip = FALSE)
msg("reading other files")
HL <- rd_lines(P_HOUR); DL <- rd_lines(P_DRH); UL <- rd_lines(P_UNITS); EL <- rd_lines(P_EVENTS); BL <- rd_lines(BOOT_PATH); B5L <- rd_lines(P_B5)
hf <- fields(HL[-1], 12); df_ <- fields(DL[-1], 2); uf <- fields(UL[-1], 19); ef_ <- fields(EL[-1], 47)
bf <- fields(BL[-1], 100); b5f <- fields(B5L[-1], 15)
hdrH <- strsplit(HL[1], ",", fixed = TRUE)[[1]]; hdrU <- strsplit(UL[1], ",", fixed = TRUE)[[1]]
hdrE <- strsplit(EL[1], ",", fixed = TRUE)[[1]]; hdrB5 <- strsplit(B5L[1], ",", fixed = TRUE)[[1]]

# ---------------------------------------------------------------- S09 .. S14
nO <- nrow(O); nN <- nrow(NW)
chk_add("S", "S09_rows", "130987:130987", paste0(nO, ":", nN), if (nO == 130987 && nN == 130987) "P" else "F")
chk_count("S", "S10_fields", sum(cfO[-1] != 87) + sum(cfN[-1] != 89) + abs(length(cfO) - 1 - nO) + abs(length(cfN) - 1 - nN))
RX_PT <- "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:00:00\\.000Z$"
Kall <- Kof(O$predTs); KallN <- Kof(NW$predTs)
{
  v <- 0
  for (nm in KEEP_O) v <- v + (sum(hdrO == nm) != 1)
  for (nm in KEEP_N) v <- v + (sum(hdrN == nm) != 1)
  v <- v + !identical(hdrN, c(hdrO, "clockQ", "clockHrs"))
  for (pp in list(list(O$predTs, Kall), list(NW$predTs, KallN))) {
    v <- v + sum(!grepl(RX_PT, pp[[1]]))
    kk <- pp[[2]]
    v <- v + sum(diff(kk) != 1) + (kk[1] != 367421) + (kk[length(kk)] != 498407)
  }
  chk_count("S", "S11_header_grid", v)
}
# other files
hKh <- Kof(hf$m[, 1]); dKd <- Kof(df_$m[, 1])
parse_ok_pos <- function(s) { x <- num(s); sum(s != "" & (is.na(x) | x <= 0)) }
{
  v <- 0
  v <- v + (nrow(hf$m) != 130416) + hf$nbad + sum(!grepl("^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:00$", hf$m[, 1])) + sum(diff(hKh) <= 0)
  v <- v + parse_ok_pos(hf$m[, 5])
  v <- v + (nrow(df_$m) != 130987) + df_$nbad
  v <- v + (nrow(uf$m) != 225) + uf$nbad + !identical(UL[1], "unit_id,kind,event_id,cluster,onset_key,peak_key,start_key,a,b,n_hours,q,qclass,period,lf_start,lf_peak,share_lower,share_upper,share_whole,dr_fallback")
  kd <- uf$m[, 2]
  v <- v + (sum(kd == "event") != 53) + (sum(kd == "small") != 33) + (sum(kd == "bump") != 86) + (sum(kd == "recession") != 53)
  v <- v + (nrow(ef_$m) != 87) + ef_$nbad + (nrow(bf$m) != 10000) + bf$nbad + (nrow(b5f$m) != 774) + b5f$nbad
  chk_count("S", "S12_other_rows", v)
}
{
  v <- (sum(hdrH == "ef_stage") != 1) + (match("ef_stage", hdrH) != 4)
  v <- v + parse_ok_pos(hf$m[, 4])
  chk_count("S", "S13_ef_column", v)
  chk_count("S", "S14_temp_column", sum(O$tempC != "" & is.na(num(O$tempC))))
}
chk_gate("S")
msg("S09-S14 pass")

# ---------------------------------------------------------------- hourly maps
K0H <- hKh[1]
mkgrid <- function(K, K0, vals, nmax = NULL) {
  g <- rep(NA_real_, K[length(K)] - K0 + 1); ok <- which(!is.na(vals)); g[K[ok] - K0 + 1] <- vals[ok]; g
}
EFvec <- mkgrid(hKh, K0H, num(hf$m[, 4]))
LFvec <- mkgrid(hKh, K0H, num(hf$m[, 5]))
TMraw <- num(hf$m[, 7])
K0D <- dKd[1]
DRvec <- mkgrid(dKd, K0D, num(df_$m[, 2]))

# ---------------------------------------------------------------- units, events, b5
ucol <- function(nm) uf$m[, match(nm, hdrU)]
U_id <- ucol("unit_id"); U_kind <- ucol("kind"); U_period <- ucol("period")
U_start <- num(ucol("start_key")); U_peak <- num(ucol("peak_key")); U_a <- num(ucol("a")); U_b <- num(ucol("b"))
ecol <- function(nm) ef_$m[, match(nm, hdrE)]
E_t0 <- ecol("event_t0"); E_class <- ecol("event_class"); E_rs <- ecol("rl_start"); E_re <- ecol("rl_end"); E_kept <- ecol("kept")
bcol <- function(nm) b5f$m[, match(nm, hdrB5)]
B_id <- bcol("unit_id"); B_clock <- bcol("clock"); B_scen <- bcol("scenario"); B_status <- bcol("status"); B_ge10 <- bcol("b_ge10")

# ---------------------------------------------------------------- shadow arrays
est <- O$predictedCFS != "" & O$rawUnc != "" & O$corrUsed != ""
predC <- num(O$predictedCFS); rawU <- num(O$rawUnc); corrU <- num(O$corrUsed); lfCap <- num(O$lfCap)
ageL <- num(O$age_lf_h); tempC <- num(O$tempC)
estN <- NW$predictedCFS != ""
predNEW <- num(NW$predictedCFS); clockQ <- num(NW$clockQ)

# ---------------------------------------------------------------- B01 .. B04
{
  e <- which(est)
  vb <- O$lfCap[e] == "" | is.na(lfCap[e]) | lfCap[e] <= 0 | is.na(predC[e]) | predC[e] <= 0 | !(O$flowState[e] %in% c("rising", "steady", "falling"))
  chk_count("B", "B01_inputs_wellformed", sum(vb))
  chk_count("B", "B02_same_hours", sum(NW$predTs != O$predTs) + sum(est != estN))
  u_e <- rawU[e] - corrU[e]
  chk_count("B", "B03_shown_recomputed", sum(rnd(pmin(u_e, 1.2 * lfCap[e])) != predC[e]))
  chk_count("B", "B04_clock_equal", sum(is.na(clockQ[e]) | clockQ[e] != lfCap[e]))
}
chk_gate("B")

# ---------------------------------------------------------------- B05, B06 (rises)
is_es <- U_kind %in% c("event", "small")
HEAVY_EXP <- c("E2", "E7", "E8", "E27", "E31", "E39", "S40", "S45", "S53", "S54", "S58", "S63", "S64", "S73", "S74", "S76", "S79")
SHORT_EXP <- c("E6", "E11", "E13", "E14", "E50", "S15", "S27", "S82")
cf_rows <- which(B_clock == "central" & B_scen == "floor")
ub <- U_id[is_es]; ub_row <- match(ub, B_id[cf_rows])
dup_ok <- all(!is.na(ub_row)) && (sum(B_id[cf_rows] %in% ub) == length(ub))
st_es <- B_status[cf_rows][ub_row]; ge_es <- B_ge10[cf_rows][ub_row]
creek_heavy_u <- ub[st_es == "ok" & ge_es == "1"]
creek_light_u <- ub[st_es == "ok" & ge_es == "0"]
creek_nov_u <- ub[st_es == "short_data"]
per_es <- U_period[is_es]
{
  sel <- E_class == "GATE" & E_kept == "1"
  n_d <- sum(sel & E_t0 < "2020-01-01 00:00"); n_t <- sum(sel & !(E_t0 < "2020-01-01 00:00"))
  st <- Kof(rise_to_predts(E_rs[sel])); en <- Kof(rise_to_predts(E_re[sel]))
  ks <- unlist(Map(function(a, b) seq(a, b), st, en))
  ov <- sum(tabulate(ks - min(ks) + 1) >= 2)
  hd <- per_es[ub %in% creek_heavy_u]
  ids_ok <- dup_ok && setequal(creek_heavy_u, HEAVY_EXP) && length(creek_heavy_u) == length(HEAVY_EXP)
  got <- if (ids_ok) paste(n_d, n_t, length(creek_heavy_u), sum(U_period[match(creek_heavy_u, U_id)] == "pre2020"), sum(U_period[match(creek_heavy_u, U_id)] == "from2020"), ov, sep = ":") else "ids_differ"
  chk_add("B", "B05_rises", "8:13:17:3:14:0", got, if (got == "8:13:17:3:14:0") "P" else "F")
  idsl_ok <- dup_ok && setequal(creek_nov_u, SHORT_EXP) && length(creek_nov_u) == length(SHORT_EXP)
  got <- if (idsl_ok) paste(length(creek_light_u), sum(U_period[match(creek_light_u, U_id)] == "pre2020"), sum(U_period[match(creek_light_u, U_id)] == "from2020"), length(creek_nov_u), sep = ":") else "ids_differ"
  chk_add("B", "B06_creek_split", "61:27:34:8", got, if (got == "61:27:34:8") "P" else "F")
  RL_ST <- st; RL_EN <- en
}
chk_gate("B")
msg("B checks pass")

# ---------------------------------------------------------------- check (d): first look
{
  gv <- function(vals) fl_clean(vals)
  EFd <- mkgrid(hKh, K0H, gv(num(hf$m[, 4])))
  LFd <- mkgrid(hKh, K0H, gv(num(hf$m[, 5])))
  TMd <- mkgrid(hKh, K0H, gv(TMraw))
  k <- hKh
  lf0 <- fl_interp(LFd, K0H, k, rep(-0.5, length(k)))
  lg <- fl_lag(lf0)
  tr <- fl_interp(LFd, K0H, k, 0.36 * lg)
  tc <- getv(TMd, k - K0H + 1)
  e_gf <- fl_efi(fl_interp(EFd, K0H, k, -0.64 * lg), tc)
  e_lf <- fl_efi(fl_interp(EFd, K0H, k, -lg), tc)
  ok <- !is.na(lf0) & !is.na(tr) & !is.na(e_gf) & !is.na(e_lf)
  ratio <- e_gf[ok] / e_lf[ok]
  c3 <- (1.2 * lf0[ok]) * pmax(1.0, ratio)
  ct <- fl_counts(lf0[ok], tr[ok], c3)
  expd <- c(124456, 1833, 1127, 39416, 1297)
  ids <- c("D01_hours", "D02_above_cap", "D03_above_c3", "D04_looser", "D05_looser_above_12L")
  for (i in 1:5) chk_add("D", ids[i], sprintf("%.0f", expd[i]), sprintf("%.0f", ct[[i]]), if (ct[[i]] == expd[i]) "P" else "F")
}
chk_gate("D")
msg("check (d) pass")

# ================================================================ (3) base rows, rho, YE/CEF
CLN <- c("central", "long", "short")
PER3 <- c("design", "test", "test_cut")
YN <- c("y1", "y2")
bi <- which(est & Kall >= 376200)
nb <- length(bi)
Kb <- Kall[bi]; predTs_b <- O$predTs[bi]
L <- lfCap[bi]; a <- ageL[bi]; u <- rawU[bi] - corrU[bi]; Pb <- predC[bi]; tb <- Kb * 3600000.0; tempb <- tempC[bi]
L3 <- getv(lfCap, bi - 3); L6 <- getv(lfCap, bi - 6)
c0 <- clock0f(L)
NUMV <- numbers_fn(L, rawU[bi], corrU[bi], Pb, L3, a, c0)
NUMV$P_NEW <- predNEW[bi]
RHO1 <- rho_fn(L, a, tb, tempb, EFvec, K0H, 12050.0)
RHO2 <- rho_fn(L, a, tb, tempb, EFvec, K0H, 20000.0)
yc <- ye_cef(L, u, RHO1$rho); yc2 <- ye_cef(L, u, RHO2$rho)
NUMV$YE <- yc$YE; NUMV$CEF <- yc$CEF; NUMV$YE_run <- yc2$YE; NUMV$CEF_run <- yc2$CEF
rho <- RHO1$rho; validr <- RHO1$valid
per_b <- period_of(predTs_b)
pm <- list(design = per_b == "design", test = per_b == "test", test_cut = per_b == "test" & in_cut(predTs_b))
mon_b <- mon_idx(predTs_b, per_b)
year_b <- as.numeric(substr(predTs_b, 1, 4))
msg("base rows: ", nb, " (design ", sum(pm$design), ", test ", sum(pm$test), ")")

# ---------------------------------------------------------------- check (e) HE01..HE11
HE <- list(
  c("2013-10-07T10", "15.064341:3.480000:3.445607:2.460000:1.024734:1404.000000:1279.000000:1.024734:1404.000000:1279.000000"),
  c("2013-01-31T08", "7.047447:8.115975:6.039041:2.460000:2.069173:45936.000000:37501.000000:1.992951:44244.000000:37501.000000"),
  c("2021-11-14T05", "9.003154:4.956298:4.531092:2.360000:1.235756:7439.000000:8032.000000:1.235756:7439.000000:8032.000000"),
  c("2013-11-12T14", "12.276764::3.300000:2.460000:1.000000:2500.000000:2275.000000:1.000000:2500.000000:2275.000000"),
  c("2013-11-13T19", "12.643387:3.260000:3.230000:2.460000:1.023003:2353.000000:2230.000000:1.023003:2353.000000:2230.000000"),
  c("2014-05-17T19", "7.047447:20.014073:19.175939:2.460000:1.000000:152000.000000:144170.000000:1.000000:152000.000000:144170.000000"),
  c("2013-06-11T20", "7.047447:7.288537:7.622673:2.460000:0.895594:20823.000000:15424.000000:0.893831:20782.000000:15424.000000"),
  c("2022-01-16T17", "8.378699:4.974747:5.017537:2.360000:0.979990:7232.000000:7075.000000:0.979990:7232.000000:7075.000000"),
  c("2018-06-11T15", "7.047447:7.802610:7.471551:2.460000:1.112550:23252.000000:25399.000000:1.132636:23672.000000:25399.000000"),
  c("2020-01-25T16", "7.047447:5.478658:5.007327:2.460000:1.247694:16719.000000:16204.000000:1.266215:16967.000000:16204.000000"),
  c("2023-09-01T06", "15.064341:3.689676:3.585607:2.460000:1.072919:653.000000:693.000000:1.072919:653.000000:693.000000"))
cmp_strs <- function(e, g, intidx = integer(0)) {
  sp <- function(x) { p <- strsplit(paste0(x, "|"), ":", fixed = TRUE)[[1]]; p[length(p)] <- substr(p[length(p)], 1, nchar(p[length(p)]) - 1); p }
  pe <- sp(e); pg <- sp(g)
  if (length(pe) != length(pg)) return(FALSE)
  for (i in seq_along(pe)) {
    if (pe[i] == pg[i]) next
    if (i %in% intidx) return(FALSE)
    if (pe[i] == "" || pg[i] == "") return(FALSE)
    if (abs(mic(pe[i]) - mic(pg[i])) > 1) return(FALSE)
  }
  TRUE
}
he_string <- function(i) {
  paste(fmt6(RHO1$lag[i]), fmt6(RHO1$S1[i]), fmt6(RHO1$S2[i]), fmt6(RHO1$k[i]), fmt6(rho[i]), fmt6(NUMV$YE[i]), fmt6(NUMV$CEF[i]),
        fmt6(RHO2$rho[i]), fmt6(NUMV$YE_run[i]), fmt6(NUMV$CEF_run[i]), sep = ":")
}
for (i in seq_along(HE)) {
  ix <- match(Kof(HE[[i]][1]), Kb)
  got <- if (is.na(ix)) "hour_not_found" else he_string(ix)
  ok <- !is.na(ix) && cmp_strs(HE[[i]][2], got, c(6, 7, 9, 10))
  chk_add("HE", sprintf("HE%02d_%s", i, HE[[i]][1]), HE[[i]][2], got, if (ok) "P" else "F")
}
chk_gate("HE")
msg("check (e) pass")

# ---------------------------------------------------------------- identities X01..X04
{
  g15all <- u > 1.2 * L & rho > 1.0
  chk_count("X", "X01_cef_eq_p_outside_g15", sum(!g15all & NUMV$CEF != NUMV$P))
  chk_count("X", "X02_ye_eq_y0_on_fallback", sum(!validr & NUMV$YE != NUMV$Y0))
  chk_count("X", "X03_cef_not_below_p", sum(NUMV$CEF < NUMV$P))
  chk_count("X", "X04_run_equals_main_low", x04_count(L, NUMV$YE, NUMV$CEF, NUMV$YE_run, NUMV$CEF_run))
}
chk_gate("X")
msg("identities pass")

# ================================================================ (4) clocks, sets, groups, accounting
hardb <- O$truthDependentHard[bi]; hardN <- NW$truthDependentHard[bi]
fsb <- O$flowState[bi]
CK <- list()
for (cl in CLN) {
  cc <- switch(cl, central = c0, long = 1.23 * c0, short = 0.30 * c0)
  tau <- tb + cc * 3600000.0
  yd <- yard_fn(LFvec, K0H, DRvec, K0D, tau, cc)
  Dp <- placebo_fn(DRvec, K0D, yd$xDR)
  stp <- step_of(rep(TRUE, nb), rep(FALSE, nb), yd$T1raw, yd$D, hardb, a)
  stpP <- step_of(rep(TRUE, nb), rep(FALSE, nb), yd$T1raw, Dp, hardb, a)
  CK[[cl]] <- list(c = cc, T1raw = yd$T1raw, T1 = yd$T1raw, D = yd$D, T2 = yd$T2, Dp = Dp, T2p = yd$T1raw - Dp, stp = stp, stpP = stpP,
                   rs = stp == 0, g14 = stp == 9, rsP = stpP == 0)
}
msg("clocks built")
# clock-independent group rules
U_es_start <- U_start[is_es]; U_es_peak <- U_peak[is_es]
g02 <- rule_g02(L, L6)
g04 <- in_ranges(Kb, U_es_start, U_es_peak)
g05 <- in_ranges(Kb, RL_ST, RL_EN)
uidx <- function(ids) match(ids, U_id)
cm <- creek_members(Kb, list(st = U_start[uidx(creek_heavy_u)], en = U_peak[uidx(creek_heavy_u)]),
                    list(st = U_start[uidx(creek_light_u)], en = U_peak[uidx(creek_light_u)]),
                    list(st = U_start[uidx(creek_nov_u)], en = U_peak[uidx(creek_nov_u)]))
g06 <- cm$g06; g07 <- cm$g07
g08 <- rule_g08(L, in_ranges(Kb, U_a, U_b))
g09 <- rule_g09(L); g10 <- rule_g10(L)
g11 <- rule_g11(fsb, g02); g12 <- rule_g12(u, L, g02)
g15 <- rule_g15(u, L, rho); g16 <- rule_g16(rho); g22 <- rule_g22(rho)
ice_b <- ice_fn(tempb, as.numeric(substr(predTs_b, 6, 7)))
G14IDS <- c("all", "lf_rising", "lf_not_rising", "rl_rises", "rl_large", "creek_heavy", "creek_rest", "low_water", "high_12_20", "high_20plus", "upstream_rising", "app_ahead", "creek_hours", "old_readings")
GEFIDS <- c("caps_differ", "ef_front", "cap_failed", "caps_differ_rising", "caps_differ_not_rising", "all_valid_rho", "lf_rising_valid_rho", "all_rho_le_1_5")
GAL <- list()   # GAL[[cl]][[gid]] logical over base rows
for (cl in CLN) {
  K_ <- CK[[cl]]; rs <- K_$rs
  GAL[[cl]] <- list(
    all = rs, lf_rising = rs & g02, lf_not_rising = rs & !g02, rl_rises = rs & g04, rl_large = rs & g05, creek_heavy = rs & g06,
    creek_rest = rs & g07, low_water = rs & g08, high_12_20 = rs & g09, high_20plus = rs & g10, upstream_rising = rs & g11,
    app_ahead = rs & g12, creek_hours = rs & rule_g13(K_$D, K_$T1raw), old_readings = K_$g14,
    caps_differ = rs & g15, ef_front = rs & g16, caps_differ_rising = rs & g15 & g02, caps_differ_not_rising = rs & g15 & !g02,
    all_valid_rho = rs & validr, lf_rising_valid_rho = rs & validr & g02, all_rho_le_1_5 = rs & g22,
    lf_rising_placebo = K_$rsP & g02)
}
# ---------------------------------------------------------------- row_accounting.csv
ACC_COND <- c("read", "no_estimate", "burn_in", "y1_missing", "y1_out_of_range", "creek_missing", "y2_not_positive", "hard_flag_old", "age_blank", "old_reading")
ACC_COND_P <- ACC_COND; ACC_COND_P[6] <- "creek_placebo_missing"; ACC_COND_P[7] <- "y2_placebo_not_positive"
acc_lines <- character(0)
for (scope in c(CLN, paste0("placebo_", CLN))) {
  isP <- grepl("placebo", scope); cl <- sub("placebo_", "", scope)
  stp <- if (isP) CK[[cl]]$stpP else CK[[cl]]$stp
  drop <- c(0, sum(!est), sum(est & Kall < 376200), sapply(3:9, function(k) sum(stp == k)))
  left <- numeric(10); left[1] <- nO
  rin <- numeric(10); rin[1] <- nO
  for (k in 2:10) { rin[k] <- left[k - 1]; left[k] <- rin[k] - drop[k] }
  cond <- if (isP) ACC_COND_P else ACC_COND
  acc_lines <- c(acc_lines, paste(scope, 0:9, cond, fmtI(rin), fmtI(drop), fmtI(left), sep = ","))
  CK[[cl]][[if (isP) "accP" else "acc"]] <- left
}
ACSPLIT <- list()
for (cl in CLN) {
  rs <- CK[[cl]]$rs
  ACSPLIT[[cl]] <- creek_split_rows(g04[rs], g06[rs], g07[rs])
  sc <- paste0("creek_split_", cl); rw <- ACSPLIT[[cl]]
  acc_lines <- c(acc_lines,
                 paste(sc, 0, "rl_rises", fmtI(rw$rl[1]), fmtI(rw$rl[2]), fmtI(rw$rl[3]), sep = ","),
                 paste(sc, 1, "creek_heavy", fmtI(rw$heavy[1]), fmtI(rw$heavy[2]), fmtI(rw$heavy[3]), sep = ","),
                 paste(sc, 2, "no_usable_volume", fmtI(rw$nov[1]), fmtI(rw$nov[2]), fmtI(rw$nov[3]), sep = ","))
}
OUTF <- list()
OUTF[["row_accounting.csv"]] <- c("scope,step,condition,rows_in,rows_dropped,rows_left", acc_lines)

# ---------------------------------------------------------------- groups.csv and groups_ef.csv
gn <- function(cl, gid, p) sum(GAL[[cl]][[gid]] & pm[[p]])
GROWS <- list()   # groups.csv rows
for (p in PER3) for (gid in c(G14IDS, "lf_rising_placebo")) for (cl in CLN) GROWS[[length(GROWS) + 1]] <- c(p, gid, cl, gn(cl, gid, p))
OUTF[["groups.csv"]] <- c("period,group,clock,n", vapply(GROWS, function(r) paste(r[1], r[2], r[3], fmtI(as.numeric(r[4])), sep = ","), ""))

GEFROWS <- list()  # period, group, clock, yardstick, n, nfb, n15, n2, nice (character; "" blank)
for (p in PER3) for (gid in c(G14IDS, GEFIDS)) {
  if (gid == "cap_failed") {
    for (cl in CLN) for (y in YN) {
      T <- if (y == "y1") CK[[cl]]$T1raw else CK[[cl]]$T2
      sel <- CK[[cl]]$rs & rule_g17(T, L) & pm[[p]]
      GEFROWS[[length(GEFROWS) + 1]] <- c(p, gid, cl, y, fmtI(sum(sel)), "", "", "", "")
    }
  } else {
    for (cl in CLN) {
      sel <- GAL[[cl]][[gid]] & pm[[p]]
      GEFROWS[[length(GEFROWS) + 1]] <- c(p, gid, cl, "", fmtI(sum(sel)), fmtI(sum(sel & !validr)), fmtI(sum(sel & rho > 1.5)), fmtI(sum(sel & rho > 2.0)),
                                          if (gid %in% c("caps_differ", "ef_front")) fmtI(sum(sel & ice_b)) else "")
    }
  }
}
OUTF[["groups_ef.csv"]] <- c("period,group,clock,yardstick,n,n_fallback,n_rho15,n_rho2,n_ice", vapply(GEFROWS, paste, "", collapse = ","))
gef_get <- function(p, gid, cl, y = "") { for (r in GEFROWS) if (r[1] == p && r[2] == gid && r[3] == cl && r[4] == y) return(r); NULL }

# ---------------------------------------------------------------- expected counts and checks G, GE, AC, FB, RH, IC
tbl <- function(txt) { x <- read.table(text = txt, header = FALSE, stringsAsFactors = FALSE); m <- as.matrix(x[, -1]); rownames(m) <- x[[1]]; m }
EXP_G <- list(
  central = tbl("all 59487 59250 55712
lf_rising 4344 4398 4126
lf_not_rising 55143 54852 51586
rl_rises 2116 2936 2805
rl_large 270 452 415
creek_heavy 63 382 382
creek_rest 1664 2426 2295
low_water 10103 15450 13491
high_12_20 10641 7271 7228
high_20plus 11621 4480 4459
upstream_rising 6801 7030 6497
app_ahead 3434 4365 3943
creek_hours 962 1403 1252
old_readings 48 225 215
lf_rising_placebo 4290 4398 4126"),
  long = tbl("all 59480 59403 55868
lf_rising 4343 4421 4149
lf_not_rising 55137 54982 51719
rl_rises 2116 2931 2800
rl_large 270 452 415
creek_heavy 63 382 382
creek_rest 1664 2426 2295
low_water 10100 15611 13653
high_12_20 10642 7271 7228
high_20plus 11621 4480 4459
upstream_rising 6800 7031 6498
app_ahead 3434 4388 3967
creek_hours 955 1400 1251
old_readings 52 88 76
lf_rising_placebo 4290 4421 4149"),
  short = tbl("all 59521 59301 55754
lf_rising 4343 4410 4138
lf_not_rising 55178 54891 51616
rl_rises 2115 2919 2788
rl_large 269 452 415
creek_heavy 63 382 382
creek_rest 1664 2426 2295
low_water 10115 15512 13549
high_12_20 10642 7271 7228
high_20plus 11623 4480 4459
upstream_rising 6803 7020 6487
app_ahead 3432 4363 3939
creek_hours 1009 1428 1274
old_readings 31 179 175
lf_rising_placebo 4292 4410 4138"))
cnt_chk <- function(fam, id, exp, got) chk_add(fam, id, sprintf("%.0f", exp), sprintf("%.0f", got), if (exp == got) "P" else "F")
for (i in seq_along(GROWS)) {
  r <- GROWS[[i]]
  cnt_chk("G", sprintf("G%03d_%s_%s_%s", i, r[1], r[2], r[3]), EXP_G[[r[3]]][r[2], match(r[1], PER3)], as.numeric(r[4]))
}
chk_gate("G")
EXP_GE <- list(
  central = tbl("caps_differ 1841 1993 1833
ef_front 2360 2021 1927
cap_failed_y1 776 1129 1025
cap_failed_y2 622 923 835
caps_differ_rising 813 735 674
caps_differ_not_rising 1028 1258 1159
all_valid_rho 58905 57284 53767
lf_rising_valid_rho 4282 4248 3976
all_rho_le_1_5 59391 59167 55629"),
  long = tbl("caps_differ 1842 1996 1836
ef_front 2361 2020 1926
cap_failed_y1 1035 1450 1324
cap_failed_y2 842 1207 1100
caps_differ_rising 813 735 674
caps_differ_not_rising 1029 1261 1162
all_valid_rho 58898 57359 53845
lf_rising_valid_rho 4281 4257 3985
all_rho_le_1_5 59384 59320 55785"),
  short = tbl("caps_differ 1839 1990 1830
ef_front 2358 2011 1917
cap_failed_y1 164 279 243
cap_failed_y2 115 210 184
caps_differ_rising 811 735 674
caps_differ_not_rising 1028 1255 1156
all_valid_rho 58939 57301 53775
lf_rising_valid_rho 4281 4253 3981
all_rho_le_1_5 59425 59218 55671"))
{
  k <- 0
  for (r in GEFROWS) {
    if (!(r[2] %in% GEFIDS)) next
    k <- k + 1
    key <- if (r[2] == "cap_failed") paste0("cap_failed_", r[4]) else r[2]
    id <- if (r[2] == "cap_failed") sprintf("GE%03d_%s_cap_failed_%s_%s", k, r[1], r[3], r[4]) else sprintf("GE%03d_%s_%s_%s", k, r[1], r[2], r[3])
    cnt_chk("GE", id, EXP_GE[[r[3]]][key, match(r[1], PER3)], as.numeric(r[5]))
  }
}
chk_gate("GE")
EXP_AC <- list(central = c("5052:0:5052", "5052:445:4607", "4607:517:4090"), long = c("5047:0:5047", "5047:445:4602", "4602:512:4090"), short = c("5034:0:5034", "5034:445:4589", "4589:499:4090"))
{
  k <- 0
  for (cl in CLN) {
    rw <- ACSPLIT[[cl]]; gots <- c(paste(rw$rl, collapse = ":"), paste(rw$heavy, collapse = ":"), paste(rw$nov, collapse = ":"))
    for (j in 1:3) {
      k <- k + 1
      chk_add("AC", sprintf("AC%02d_creek_split_%s_%s", k, cl, c("rl_rises", "creek_heavy", "no_usable_volume")[j]), EXP_AC[[cl]][j], gots[j], if (gots[j] == EXP_AC[[cl]][j]) "P" else "F")
    }
  }
}
chk_gate("AC")
EXP_FB <- tbl("all 582 1966 1945
lf_rising 62 150 150
lf_not_rising 520 1816 1795
rl_rises 0 6 6
rl_large 0 0 0
creek_heavy 0 0 0
creek_rest 0 0 0
low_water 36 615 603
high_12_20 70 375 375
high_20plus 168 128 128
upstream_rising 42 184 184
app_ahead 24 157 157
creek_hours 11 8 8
old_readings 0 121 116
caps_differ 0 0 0
ef_front 0 0 0
caps_differ_rising 0 0 0
caps_differ_not_rising 0 0 0
all_valid_rho 0 0 0
lf_rising_valid_rho 0 0 0
all_rho_le_1_5 582 1966 1945")
{
  k <- 0
  for (gid in rownames(EXP_FB)) for (p in PER3) {
    k <- k + 1
    cnt_chk("FB", sprintf("FB%02d_%s_%s_central", k, gid, p), EXP_FB[gid, match(p, PER3)], as.numeric(gef_get(p, gid, "central")[6]))
  }
  for (cl in c("long", "short")) {
    ex <- if (cl == "long") c(582, 2044, 2023) else c(582, 2000, 1979)
    for (j in 1:3) { k <- k + 1; cnt_chk("FB", sprintf("FB%02d_all_%s_%s", k, PER3[j], cl), ex[j], as.numeric(gef_get(PER3[j], "all", cl)[6])) }
  }
}
chk_gate("FB")
{
  k <- 0
  for (cl in CLN) for (p in PER3) {
    k <- k + 1; r <- gef_get(p, "all", cl)
    got <- paste(r[7], r[8], sep = ":"); ex <- c(design = "96:22", test = "83:14", test_cut = "83:14")[[p]]
    chk_add("RH", sprintf("RH%02d_%s_%s", k, cl, p), ex, got, if (got == ex) "P" else "F")
  }
}
chk_gate("RH")
{
  k <- 0
  exv <- list(caps_differ = c(610, 371, 371), ef_front = c(938, 543, 543))
  for (gid in c("caps_differ", "ef_front")) for (j in 1:3) {
    k <- k + 1
    cnt_chk("IC", sprintf("IC%02d_%s_%s_central", k, gid, PER3[j]), exv[[gid]][j], as.numeric(gef_get(PER3[j], gid, "central")[9]))
  }
}
chk_gate("IC")
msg("G/GE/AC/FB/RH/IC pass")

# ---------------------------------------------------------------- bands.csv and bands_ef.csv (counts checked BD, RB)
BANDROWS <- list()   # split, period, clock, band, n, 8 strings
for (sp in c("rising", "not_rising")) for (p in c("design", "test")) for (cl in CLN) {
  K_ <- CK[[cl]]
  base <- GAL[[cl]][[if (sp == "rising") "lf_rising" else "lf_not_rising"]] & pm[[p]]
  bidx <- band_idx(u, L)
  for (b in 0:7) {
    sel <- which(base & bidx == b)
    if (length(sel) == 0) BANDROWS[[length(BANDROWS) + 1]] <- c(sp, p, cl, BAND7[b + 1], "0", rep("", 8))
    else BANDROWS[[length(BANDROWS) + 1]] <- c(sp, p, cl, BAND7[b + 1], fmtI(length(sel)), band_stats(u[sel], L[sel], K_$T1raw[sel], K_$T2[sel]))
  }
}
OUTF[["bands.csv"]] <- c("split,period,clock,band,n,r_median,h,y1_mean,y1_median,y1_share_gt12,y2_mean,y2_median,y2_share_gt12", vapply(BANDROWS, paste, "", collapse = ","))
BEFROWS <- list()
capd <- u > 1.2 * L
for (p in c("design", "test")) for (cl in CLN) {
  K_ <- CK[[cl]]; bnd <- rho_band(rho, validr)
  for (b in RBAND) {
    sel <- which(K_$rs & capd & pm[[p]] & bnd == b)
    if (length(sel) == 0) BEFROWS[[length(BEFROWS) + 1]] <- c(p, cl, b, "0", rep("", 5))
    else BEFROWS[[length(BEFROWS) + 1]] <- c(p, cl, b, fmtI(length(sel)), bandef_stats(u[sel], L[sel], K_$T1raw[sel], K_$T2[sel]))
  }
}
OUTF[["bands_ef.csv"]] <- c("period,clock,band,n,u_over_l_median,y1_median,y1_share_gt12,y2_median,y2_share_gt12", vapply(BEFROWS, paste, "", collapse = ","))
EXP_BD <- list(rising_design = c(675, 846, 1273, 709, 319, 249, 173, 100), rising_test = c(1069, 936, 1015, 605, 259, 263, 186, 65),
               not_rising_design = c(2148, 31631, 17930, 2170, 680, 399, 122, 63), not_rising_test = c(2951, 29850, 17686, 2634, 876, 544, 231, 80))
{
  k <- 0
  for (sp in c("rising", "not_rising")) for (p in c("design", "test")) for (b in 1:8) {
    k <- k + 1
    r <- NULL; for (rr in BANDROWS) if (rr[1] == sp && rr[2] == p && rr[3] == "central" && rr[4] == BAND7[b]) r <- rr
    cnt_chk("BD", sprintf("BD%02d_%s_%s_%s", k, sp, p, BAND7[b]), EXP_BD[[paste(sp, p, sep = "_")]][b], as.numeric(r[5]))
  }
}
chk_gate("BD")
EXP_RB <- tbl("lt_1.0 211 400 210 404 211 397
1.0_1.05 612 760 612 759 612 758
1.05_1.10 388 418 388 419 387 417
1.10_1.20 467 428 468 429 466 429
ge_1.20 408 438 408 441 408 438
fallback 19 60 19 66 19 60")
{
  k <- 0
  for (rr in BEFROWS) {
    k <- k + 1
    col <- (match(rr[2], CLN) - 1) * 2 + match(rr[1], c("design", "test"))
    cnt_chk("RB", sprintf("RB%02d_%s_%s_%s", k, rr[1], rr[2], rr[3]), EXP_RB[rr[3], col], as.numeric(rr[4]))
  }
}
chk_gate("RB")
msg("BD/RB pass")

# ================================================================ (8) checks (a), (b), (c)
CA_TXT <- "design,all,P,central,59616,2119,2.665392,2.220880,-0.148001,2.177268,2.802939,0.577524
design,all,P,long,59613,2120,2.836630,2.063308,-0.153432,2.303189,2.578297,0.566508
design,all,P,short,59632,2116,2.250470,3.313657,-0.115507,1.816139,4.284612,0.630511
design,all,N,central,59616,2119,2.529522,3.515835,0.645388,2.064882,4.020733,1.413911
design,all,N,long,59613,2120,2.642041,3.304648,0.607786,2.152215,3.749182,1.361844
design,all,N,short,59632,2116,2.220284,4.407030,0.783612,1.794339,5.010732,1.600191
test,all,P,central,59708,2549,3.954244,3.461848,-0.243505,3.071615,4.317679,0.683429
test,all,P,long,59708,2549,4.197093,3.307764,-0.244258,3.307764,4.128425,0.678750
test,all,P,short,59712,2544,3.274049,4.509981,-0.231382,2.522106,5.596865,0.717414
test,all,N,central,59708,2549,3.743217,4.945736,0.665638,2.870637,5.617338,1.621873
test,all,N,long,59708,2549,3.905674,4.702887,0.641380,3.031420,5.364440,1.591834
test,all,N,short,59712,2544,3.248928,5.618636,0.754461,2.498660,6.380627,1.738909
design,lf_rising,P,central,4371,844,15.442690,2.653855,-3.864258,11.278884,5.147563,-1.398885
design,lf_rising,P,long,4369,842,16.433967,2.151522,-4.854995,11.696040,4.303044,-2.460781
design,lf_rising,P,short,4369,841,12.474250,7.049668,-0.323812,9.040970,14.053559,2.379861
design,lf_rising,N,central,4371,844,14.298787,11.507664,1.991042,10.340883,14.253031,4.964042
design,lf_rising,N,long,4369,842,14.648661,9.979400,0.634335,10.437171,12.130922,3.417384
design,lf_rising,N,short,4369,841,12.153811,18.448157,6.558631,8.834974,21.606775,10.102535
test,lf_rising,P,central,4464,778,21.348566,3.068996,-5.836749,14.695341,6.003584,-2.481301
test,lf_rising,P,long,4476,778,22.319035,2.636282,-6.505955,15.616622,5.317248,-3.202291
test,lf_rising,P,short,4470,778,19.194631,6.733781,-3.306468,13.646532,13.266219,0.286735
test,lf_rising,N,central,4464,778,19.802867,11.693548,-1.317554,13.239247,13.799283,2.271665
test,lf_rising,N,long,4476,778,20.196604,9.986595,-2.162769,13.672922,12.220733,1.356402
test,lf_rising,N,short,4470,778,18.970917,16.621924,1.726313,13.445190,19.955257,5.616131
design,rl_large,P,central,270,138,32.962963,11.481481,-8.401640,29.259259,18.148148,-4.179174
design,rl_large,P,long,270,138,35.185185,8.148148,-10.890141,31.851852,15.555556,-7.041486
design,rl_large,P,short,269,137,21.561338,24.163569,-0.415986,18.959108,36.431227,4.793860
design,rl_large,N,central,270,138,23.333333,44.444444,30.059201,21.111111,48.888889,40.383003
design,rl_large,N,long,270,138,23.703704,41.851852,23.390943,22.592593,45.185185,31.538372
design,rl_large,N,short,269,137,18.215613,52.044610,52.182636,16.356877,55.762082,69.026521
test,rl_large,P,central,452,240,24.778761,9.955752,-4.520439,19.469027,19.469027,0.368643
test,rl_large,P,long,452,240,29.424779,7.964602,-7.029392,24.778761,14.159292,-2.314935
test,rl_large,P,short,452,240,12.168142,23.893805,3.620096,8.628319,43.141593,9.265043
test,rl_large,N,central,452,240,18.805310,44.911504,31.912640,14.380531,48.230088,39.281648
test,rl_large,N,long,452,240,20.353982,40.486726,27.934915,16.371681,42.920354,34.951439
test,rl_large,N,short,452,240,11.946903,53.761062,44.005236,8.407080,59.513274,52.725625"
CB_TXT <- "design,all,central,Y0,59970,2.911800,980
design,all,central,Y1,59970,2.902187,461
design,all,long,Y0,59966,3.380650,1307
design,all,long,Y1,59966,3.287935,644
design,all,short,Y0,59987,1.385672,210
design,all,short,Y1,59987,1.960639,72
test,all,central,Y0,59368,3.495712,1355
test,all,central,Y1,59368,3.878856,762
test,all,long,Y0,59402,3.992149,1709
test,all,long,Y1,59402,4.325983,989
test,all,short,Y0,59369,1.657724,345
test,all,short,Y1,59369,2.529945,134
design,lf_rising,central,Y0,4395,8.554867,539
design,lf_rising,central,Y1,4395,7.878264,122
design,lf_rising,long,Y0,4395,9.679352,705
design,lf_rising,long,Y1,4395,8.214069,186
design,lf_rising,short,Y0,4395,4.535602,140
design,lf_rising,short,Y1,4395,8.752295,24
test,lf_rising,central,Y0,4397,9.697925,608
test,lf_rising,central,Y1,4397,12.163506,157
test,lf_rising,long,Y0,4412,10.746142,752
test,lf_rising,long,Y1,4412,12.744877,203
test,lf_rising,short,Y0,4403,5.255851,202
test,lf_rising,short,Y1,4403,11.598876,34
design,rl_rises,central,Y0,2220,7.461422,300
design,rl_rises,central,Y1,2220,6.169229,120
design,rl_rises,long,Y0,2220,8.696475,381
design,rl_rises,long,Y1,2220,6.994994,175
design,rl_rises,short,Y0,2220,3.407667,65
design,rl_rises,short,Y1,2220,5.040006,21
test,rl_rises,central,Y0,2948,8.895538,485
test,rl_rises,central,Y1,2948,7.709979,225
test,rl_rises,long,Y0,2948,10.311728,606
test,rl_rises,long,Y1,2948,8.725415,303
test,rl_rises,short,Y0,2945,4.068179,131
test,rl_rises,short,Y1,2945,5.824023,41"
CC_TXT <- "central,2020-07-22T06:00:00.000Z,2798.166622,406.047029,2392.119593
central,2020-09-10T06:00:00.000Z,5712.402073,1448.717933,4263.684139
central,2020-09-10T08:00:00.000Z,5805.278062,1455.108396,4350.169665
long,2020-07-22T06:00:00.000Z,2810.000000,414.567846,2395.432154
long,2020-09-10T06:00:00.000Z,5795.610800,1465.960558,4329.650241
long,2020-09-10T08:00:00.000Z,5722.685766,1413.877078,4308.808688
short,2020-09-10T09:00:00.000Z,5770.601798,1316.969000,4453.632798"
tl <- function(txt) strsplit(strsplit(txt, "\n", fixed = TRUE)[[1]], ",", fixed = TRUE)
{
  rows <- tl(CA_TXT); k <- 0
  for (r in rows) {
    k <- k + 1
    per <- r[1]; grp <- r[2]; nmb <- r[3]; cl <- r[4]
    K_ <- CK[[cl]]
    set <- (K_$stp == 0 | K_$stp >= 7) & pm[[per]]
    mem <- switch(grp, all = set, lf_rising = set & g02, rl_large = set & g05)
    ii <- which(mem); n <- length(ii)
    X <- NUMV[[nmb]][ii]
    e1 <- err_fn(X, K_$T1raw[ii]); e2 <- err_fn(X, K_$T2[ii])
    got <- paste(fmtI(n), fmtI(sum(u[ii] > 1.2 * L[ii])),
                 fmt6((100.0 * sum(e1 <= -15.0)) / n), fmt6((100.0 * sum(e1 >= 15.0)) / n), fmt6(sum(e1) / n),
                 fmt6((100.0 * sum(e2 <= -15.0)) / n), fmt6((100.0 * sum(e2 >= 15.0)) / n), fmt6(sum(e2) / n), sep = ":")
    ex <- paste(r[5:12], collapse = ":")
    chk_add("CA", sprintf("CA%02d_%s_%s_%s_%s", k, grp, per, nmb, cl), ex, got, if (cmp_strs(ex, got, c(1, 2))) "P" else "F")
  }
}
chk_gate("CA")
{
  rows <- tl(CB_TXT); k <- 0
  for (r in rows) {
    k <- k + 1
    per <- r[1]; grp <- r[2]; cl <- r[3]; nmb <- r[4]
    K_ <- CK[[cl]]
    set <- inrange(K_$T1raw) & hardb != "1" & hardN != "1" & pm[[per]]
    mem <- switch(grp, all = set, lf_rising = set & g02, rl_rises = set & g04)
    ii <- which(mem); n <- length(ii)
    e1 <- err_fn(NUMV[[nmb]][ii], K_$T1raw[ii])
    got <- paste(fmtI(n), fmt6(sum(abs(e1)) / n), fmtI(sum(e1 <= -15.0)), sep = ":")
    ex <- paste(r[5:7], collapse = ":")
    chk_add("CB", sprintf("CB%02d_%s_%s_%s_%s", k, grp, per, nmb, cl), ex, got, if (cmp_strs(ex, got, c(1, 3))) "P" else "F")
  }
}
chk_gate("CB")
{
  rows <- tl(CC_TXT); k <- 0
  for (r in rows) {
    k <- k + 1
    ix <- match(Kof(r[2]), Kb)
    K_ <- CK[[r[1]]]
    got <- paste(fmt6(K_$T1raw[ix]), fmt6(K_$D[ix]), fmt6(K_$T2[ix]), sep = ":")
    ex <- paste(r[3:5], collapse = ":")
    chk_add("CC", sprintf("CC%02d_%s_%s", k, r[1], r[2]), ex, got, if (cmp_strs(ex, got)) "P" else "F")
  }
}
chk_gate("CC")
msg("checks (a), (b), (c) pass")

# ================================================================ (9) tables
ECACHE <- new.env()
E_ <- function(cl, y, nm) {
  key <- paste(cl, y, nm, sep = "|")
  v <- ECACHE[[key]]
  if (is.null(v)) { T <- if (y == "y1") CK[[cl]]$T1raw else CK[[cl]]$T2; v <- err_fn(NUMV[[nm]], T); ECACHE[[key]] <- v }
  v
}
cell_row <- function(e) {
  n <- length(e)
  if (n == 0) return(c("0", rep("", 11)))
  ae <- abs(e)
  c(fmtI(n), fmt6(sum(ae) / n), fmt6(sum(e) / n),
    fmt6((100.0 * sum(e <= -15.0)) / n), fmt6((100.0 * sum(e >= 15.0)) / n), fmt6((100.0 * sum(ae >= 15.0)) / n),
    fmt6((100.0 * sum(e <= -10.0)) / n), fmt6((100.0 * sum(e >= 10.0)) / n), fmt6((100.0 * sum(ae >= 10.0)) / n),
    fmt6((100.0 * sum(e <= -25.0)) / n), fmt6((100.0 * sum(e >= 25.0)) / n), fmt6((100.0 * sum(ae >= 25.0)) / n))
}
NUM11 <- c("P", "N", "Y0", "Y1", "P_NEW", "C125", "F0", "C110", "C130", "C140", "F1")
CELLH <- "period,group,clock,yardstick,number,n,mae,bias,low15,high15,off15,low10,high10,off10,low25,high25,off25"
YEARH <- "year,group,clock,yardstick,number,n,mae,bias,low15,high15,off15"

# cells.csv
msg("cells.csv")
lines <- character(0)
for (p in PER3) for (gid in G14IDS) for (cl in CLN) {
  ii <- which(GAL[[cl]][[gid]] & pm[[p]])
  for (y in YN) for (nm in NUM11) lines <- c(lines, paste(p, gid, cl, y, nm, paste(cell_row(E_(cl, y, nm)[ii]), collapse = ","), sep = ","))
}
OUTF[["cells.csv"]] <- c(CELLH, lines)
# years.csv
msg("years.csv")
lines <- character(0)
for (yr in 2012:2026) for (gid in G14IDS) for (cl in CLN) {
  ii <- which(GAL[[cl]][[gid]] & year_b == yr)
  for (y in YN) for (nm in NUM11) lines <- c(lines, paste(yr, gid, cl, y, nm, paste(cell_row(E_(cl, y, nm)[ii])[1:6], collapse = ","), sep = ","))
}
OUTF[["years.csv"]] <- c(YEARH, lines)
# cells_ef.csv
msg("cells_ef.csv")
EFGROUPS <- c(G14IDS, "caps_differ", "ef_front", "caps_differ_rising", "caps_differ_not_rising", "all_valid_rho", "lf_rising_valid_rho", "all_rho_le_1_5")
EFNUM <- list()
for (g in G14IDS) EFNUM[[g]] <- c("YE", "CEF")
EFNUM[["high_12_20"]] <- c("YE", "CEF", "YE_run", "CEF_run"); EFNUM[["high_20plus"]] <- c("YE", "CEF", "YE_run", "CEF_run")
EFNUM[["caps_differ"]] <- c("P", "N", "Y0", "Y1", "C125", "F0", "YE", "CEF"); EFNUM[["ef_front"]] <- EFNUM[["caps_differ"]]
for (g in c("caps_differ_rising", "caps_differ_not_rising", "all_valid_rho", "lf_rising_valid_rho")) EFNUM[[g]] <- c("P", "N", "Y0", "Y1", "YE", "CEF")
EFNUM[["all_rho_le_1_5"]] <- c("P", "YE")
lines <- character(0)
for (p in PER3) for (gid in EFGROUPS) for (cl in CLN) {
  ii <- which(GAL[[cl]][[gid]] & pm[[p]])
  for (y in YN) for (nm in EFNUM[[gid]]) lines <- c(lines, paste(p, gid, cl, y, nm, paste(cell_row(E_(cl, y, nm)[ii]), collapse = ","), sep = ","))
}
OUTF[["cells_ef.csv"]] <- c(CELLH, lines)
# years_ef.csv
msg("years_ef.csv")
YEGROUPS <- c(G14IDS, "caps_differ", "ef_front", "caps_differ_rising", "caps_differ_not_rising")
YENUM <- list(); for (g in G14IDS) YENUM[[g]] <- c("YE", "CEF")
for (g in c("caps_differ", "ef_front", "caps_differ_rising", "caps_differ_not_rising")) YENUM[[g]] <- c("P", "N", "Y0", "Y1", "YE", "CEF")
lines <- character(0)
for (yr in 2012:2026) for (gid in YEGROUPS) for (cl in CLN) {
  ii <- which(GAL[[cl]][[gid]] & year_b == yr)
  for (y in YN) for (nm in YENUM[[gid]]) lines <- c(lines, paste(yr, gid, cl, y, nm, paste(cell_row(E_(cl, y, nm)[ii])[1:6], collapse = ","), sep = ","))
}
OUTF[["years_ef.csv"]] <- c(YEARH, lines)

# ---------------------------------------------------------------- bootstrap draws
msg("building bootstrap draws")
BU <- matrix(num(bf$m[, 1:85]), nrow = nrow(bf$m), ncol = 85)
make_cc <- function(B) {
  J <- (BU[, 1:B, drop = FALSE] * B) %/% 1e12
  nd <- nrow(J); M <- matrix(0, nd, B)
  for (k in 1:B) { ix <- cbind(seq_len(nd), J[, k] + 1); M[ix] <- M[ix] + 1 }
  lapply(1:B, function(j) M[, j])
}
CC85 <- make_cc(85); CC83 <- make_cc(83)
BDRAWS <- list(design = list(B = 85, Cc = CC85), test = list(B = 83, Cc = CC83), test_cut = list(B = 83, Cc = CC83))
PR <- new.env()
paired_set <- function(ii, p) {
  bl <- mon_b[ii]
  spl <- split(seq_along(ii), bl)
  list(ii = ii, spl = spl, blocks = as.integer(names(spl)), B = BDRAWS[[p]]$B, Cc = BDRAWS[[p]]$Cc)
}
paired_row <- function(S, eX, eZ) {
  n <- length(S$ii)
  if (n == 0) return(c("0", "", "", "", "", "", "", "0", "10000"))
  eXs <- eX[S$ii]; eZs <- eZ[S$ii]
  dm <- abs(eXs) - abs(eZs); dn <- as.numeric(abs(eXs) >= 15.0) - as.numeric(abs(eZs) >= 15.0)
  d_mae <- sum(dm) / n; d_off <- (100.0 * sum(dn)) / n
  Sm <- numeric(S$B); So <- numeric(S$B); Nj <- numeric(S$B)
  for (q in seq_along(S$spl)) {
    ix <- S$spl[[q]]; j <- S$blocks[q] + 1
    Sm[j] <- sum(dm[ix]); So[j] <- sum(dn[ix]); Nj[j] <- length(ix)
  }
  bt <- boot_ci(Sm, So, Nj, S$Cc)
  c(fmtI(n), fmt6(d_mae), fmt6(bt$mae_lo), fmt6(bt$mae_hi), fmt6(d_off), fmt6(bt$off_lo), fmt6(bt$off_hi), fmtI(bt$n_valid), fmtI(bt$n_skipped))
}
PAIRH <- "period,group,clock,yardstick,%s,n,d_mae,mae_lo,mae_hi,d_off,off_lo,off_hi,n_valid,n_skipped"

# paired.csv
msg("paired.csv (bootstrap)")
PNUM10 <- c("N", "Y0", "Y1", "P_NEW", "C125", "F0", "C110", "C130", "C140", "F1")
lines <- character(0)
do_paired <- function(p, gid, cl, nums) {
  S <- paired_set(which(GAL[[cl]][[gid]] & pm[[p]]), p)
  out <- character(0)
  for (y in YN) for (nm in nums) {
    r <- paired_row(S, E_(cl, y, nm), E_(cl, y, "P"))
    assign(paste(p, gid, cl, y, nm, sep = "|"), r, envir = PR)
    out <- c(out, paste(p, gid, cl, y, nm, paste(r, collapse = ","), sep = ","))
  }
  out
}
for (p in c("design", "test")) for (gid in G14IDS) for (cl in CLN) lines <- c(lines, do_paired(p, gid, cl, PNUM10))
for (gid in c("all", "lf_rising")) for (cl in CLN) lines <- c(lines, do_paired("test_cut", gid, cl, c("Y0", "Y1", "C125", "F0")))
OUTF[["paired.csv"]] <- c(sprintf(PAIRH, "number"), lines)
msg("paired.csv rows: ", length(lines))

# paired_ef.csv
msg("paired_ef.csv (bootstrap)")
PAIRS4 <- c("CEF-P", "YE-P", "YE-Y0", "YE-Y1"); PAIRS6 <- c(PAIRS4, "C125-P", "F0-P"); PAIRS3 <- c("YE-P", "YE-Y0", "YE-Y1")
do_paired_ef <- function(p, gid, cl, pairs) {
  S <- paired_set(which(GAL[[cl]][[gid]] & pm[[p]]), p)
  out <- character(0)
  for (y in YN) for (pr in pairs) {
    xz <- strsplit(pr, "-", fixed = TRUE)[[1]]
    r <- paired_row(S, E_(cl, y, xz[1]), E_(cl, y, xz[2]))
    assign(paste(p, gid, cl, y, pr, sep = "|"), r, envir = PR)
    out <- c(out, paste(p, gid, cl, y, pr, paste(r, collapse = ","), sep = ","))
  }
  out
}
lines <- character(0)
PEGROUPS <- c(G14IDS, "caps_differ", "ef_front", "caps_differ_rising", "caps_differ_not_rising", "all_valid_rho", "lf_rising_valid_rho")
for (p in c("design", "test")) for (gid in PEGROUPS) for (cl in CLN) {
  pairs <- if (gid %in% c("caps_differ", "ef_front")) PAIRS6 else if (gid %in% c("all_valid_rho", "lf_rising_valid_rho")) PAIRS3 else PAIRS4
  lines <- c(lines, do_paired_ef(p, gid, cl, pairs))
}
for (gid in c("all", "lf_rising")) for (cl in CLN) lines <- c(lines, do_paired_ef("test_cut", gid, cl, c("CEF-P", "YE-P")))
OUTF[["paired_ef.csv"]] <- c(sprintf(PAIRH, "pair"), lines)
msg("paired_ef.csv rows: ", length(lines))

# cap_failed.csv
lines <- character(0)
for (p in PER3) for (cl in CLN) for (y in YN) {
  T <- if (y == "y1") CK[[cl]]$T1raw else CK[[cl]]$T2
  sel <- which(CK[[cl]]$rs & rule_g17(T, L) & pm[[p]])
  r <- capfail_row(T[sel], NUMV$CEF[sel], g15[sel])
  lines <- c(lines, paste(p, cl, y, paste(r, collapse = ","), sep = ","))
}
OUTF[["cap_failed.csv"]] <- c("period,clock,yardstick,n,n_in_g15,share_in_g15,n_cef_below,share_cef_below", lines)

# ================================================================ readings
pget <- function(p, gid, cl, y, nm) get(paste(p, gid, cl, y, nm, sep = "|"), envir = PR)
pcls <- function(r) iclass(r[6], r[7])       # class of the interval of d_off (off_lo, off_hi)
pcls_mae <- function(r) iclass(r[3], r[4])   # class of the interval of d_mae
CL_PER <- function(f) { for (p in c("design", "test")) for (cl in CLN) f(p, cl) }
RD <- character(0)   # lines of readings.csv
add <- function(env_lines, reading, subject, detail, value) paste(reading, subject, detail, value, sep = ",")

# R1, R2
read12 <- function(rname, subj, gid) {
  out <- character(0); cls <- character(0)
  for (y in c("y2", "y1")) for (p in c("design", "test")) for (cl in CLN) {
    cc <- pcls(pget(p, gid, cl, y, subj))
    if (y == "y2") cls <- c(cls, cc)
    out <- c(out, paste(rname, subj, paste(y, p, cl, sep = "|"), cc, sep = ","))
  }
  c(out, paste(rname, subj, "label", r1_label(cls), sep = ","))
}
RD <- c(RD, read12("R1", "Y1", "lf_rising"), read12("R2", "Y0", "all"), read12("R2", "Y1", "all"))
# R3
{
  cls6 <- character(0); out <- character(0)
  for (p in c("design", "test")) for (cl in CLN) {
    K_ <- CK[[cl]]
    ir <- which(GAL[[cl]]$lf_rising & pm[[p]]); ip <- which(GAL[[cl]]$lf_rising_placebo & pm[[p]])
    noff <- function(nm, T, ii) sum(abs(err_fn(NUMV[[nm]][ii], T[ii])) >= 15.0)
    o_real <- c(noff("P", K_$T1raw, ir), noff("Y1", K_$T1raw, ir), noff("P", K_$T2, ir), noff("Y1", K_$T2, ir))
    o_plac <- c(noff("P", K_$T1raw, ip), noff("Y1", K_$T1raw, ip), noff("P", K_$T2p, ip), noff("Y1", K_$T2p, ip))
    r <- r3_calc(length(ir), o_real, length(ip), o_plac)
    cls6 <- c(cls6, r$class)
    items <- c(fmtI(length(ir)), fmtI(length(ip)), fmt6(r$l1r), fmt6(r$l2r), fmt6(r$cr), fmt6(r$l1p), fmt6(r$l2p), fmt6(r$cp), fmt6(r$net), r$class)
    nms <- c("n_real", "n_plac", "lead1_real", "lead2_real", "creek_real", "lead1_plac", "lead2_plac", "creek_plac", "net", "class")
    out <- c(out, paste("R3", "Y1", paste(p, cl, nms, sep = "|"), items, sep = ","))
  }
  RD <- c(RD, out, paste("R3", "Y1", "label", r3_label(cls6), sep = ","))
}
# R4 for C125 and F0
r4_rows <- function(subj, getoff, getmae) {   # getoff(p,cl,y) -> r row for lf_rising; getmae for all
  out <- character(0); cells <- numeric(0)
  for (y in YN) for (p in c("design", "test")) for (cl in CLN) {
    ca <- r4_conda(getoff(p, cl, y)[7]); cb <- r4_condb(getmae(p, cl, y)[4]); ce <- as.numeric(ca == 1 && cb == 1)
    cells <- c(cells, ce); id <- paste(y, p, cl, sep = "|")
    out <- c(out, paste("R4", subj, paste0("cond_a|", id), fmtI(ca), sep = ","), paste("R4", subj, paste0("cond_b|", id), fmtI(cb), sep = ","),
             paste("R4", subj, paste0("cell|", id), fmtI(ce), sep = ","))
  }
  lab <- r4_label(cells)
  list(lines = c(out, paste("R4", subj, "label", lab, sep = ",")), label = lab)
}
R4_C125 <- r4_rows("C125", function(p, cl, y) pget(p, "lf_rising", cl, y, "C125"), function(p, cl, y) pget(p, "all", cl, y, "C125"))
R4_F0 <- r4_rows("F0", function(p, cl, y) pget(p, "lf_rising", cl, y, "F0"), function(p, cl, y) pget(p, "all", cl, y, "F0"))
RD <- c(RD, R4_C125$lines, R4_F0$lines)
# R5
{
  getb <- function(sp, p, cl, b) { for (r in BANDROWS) if (r[1] == sp && r[2] == p && r[3] == cl && r[4] == b) return(r); NULL }
  BANDS_R5 <- c("1.2_1.3", "1.3_1.5", "1.5_2.0", "ge_2.0")
  for (sp in c("rising", "not_rising")) {
    labs <- character(0)
    for (b in BANDS_R5) {
      nd <- as.numeric(getb(sp, "design", "central", b)[5]); nt <- as.numeric(getb(sp, "test", "central", b)[5])
      jd <- r5_judged(nd, nt)
      RD <- c(RD, paste("R5", paste(sp, b, sep = "|"), "judged", fmtI(jd), sep = ","))
      cells <- character(0)
      for (y in YN) for (p in c("design", "test")) for (cl in CLN) {
        r <- getb(sp, p, cl, b)
        med_w <- if (y == "y1") r[9] else r[12]
        cv <- r5_cell(as.numeric(r[5]), med_w, r[7])
        cells <- c(cells, cv)
        RD <- c(RD, paste("R5", paste(sp, b, sep = "|"), paste("cell", y, p, cl, sep = "|"), cv, sep = ","))
      }
      lb <- r5_band_label(cells, jd); labs <- c(labs, lb)
      RD <- c(RD, paste("R5", paste(sp, b, sep = "|"), "label", lb, sep = ","))
    }
    o <- r5_overall(labs, BANDS_R5)
    RD <- c(RD, paste("R5", sp, "overall", o$overall, sep = ","), paste("R5", sp, "bands_holds_back", o$holds, sep = ","),
            paste("R5", sp, "bands_cap_nearer", o$nearer, sep = ","), paste("R5", sp, "bands_mixed", o$mixed, sep = ","),
            paste("R5", sp, "bands_not_judged", o$notj, sep = ","))
  }
}
OUTF[["readings.csv"]] <- c("reading,subject,detail,value", RD)

# ---------------------------------------------------------------- readings_ef.csv
RE <- character(0)
R4_CEF <- r4_rows("CEF", function(p, cl, y) pget(p, "lf_rising", cl, y, "CEF-P"), function(p, cl, y) pget(p, "all", cl, y, "CEF-P"))
k3 <- sum(c(R4_C125$label, R4_F0$label, R4_CEF$label) == "qualifies")
RE <- c(RE, R4_CEF$lines, paste("R4", "all", "k_of_3", fmtI(k3), sep = ","))
# R6
{
  offc <- character(0); maec <- character(0); nph <- numeric(0); nth <- numeric(0); nre <- numeric(0)
  for (y in YN) for (p in c("design", "test")) for (cl in CLN) {
    r <- pget(p, "caps_differ", cl, y, "CEF-P")
    offc <- c(offc, pcls(r)); maec <- c(maec, pcls_mae(r))
    ii <- which(GAL[[cl]]$caps_differ & pm[[p]])
    eP <- E_(cl, y, "P")[ii]; eC <- E_(cl, y, "CEF")[ii]
    nph <- c(nph, sum(eP >= 15.0)); nth <- c(nth, sum(abs(eP) < 15.0 & abs(eC) >= 15.0)); nre <- c(nre, sum(abs(eP) >= 15.0 & abs(eC) < 15.0))
  }
  names(offc) <- CELLS12; names(maec) <- CELLS12
  ngd <- sum(GAL$central$caps_differ & pm$design); ngt <- sum(GAL$central$caps_differ & pm$test)
  rl <- r6_label(offc, maec, ngd, ngt)
  RE <- c(RE, paste("R6", "CEF", "n_g15|design|central", fmtI(ngd), sep = ","), paste("R6", "CEF", "n_g15|test|central", fmtI(ngt), sep = ","),
          paste("R6", "CEF", "gate", rl$gate, sep = ","))
  for (ms in list(list("off", offc), list("mae", maec), list("n_p_high", nph), list("n_through", nth), list("n_rescue", nre))) {
    vals <- if (is.character(ms[[2]])) unname(ms[[2]]) else fmtI(ms[[2]])
    RE <- c(RE, paste("R6", "CEF", paste(ms[[1]], CELLS12, sep = "|"), vals, sep = ","))
  }
  cand <- r6_candidate(R4_CEF$label, rl$label)
  RE <- c(RE, paste("R6", "CEF", "off_above_cells", rl$off_above, sep = ","), paste("R6", "CEF", "mae_classes", rl$mae_classes, sep = ","),
          paste("R6", "CEF", "label", rl$label, sep = ","), paste("R6", "CEF", "candidate", cand, sep = ","))
}
# R7
{
  for (pr in c("YE-P", "YE-Y0", "YE-Y1")) for (gname in c("lf_rising", "all")) for (ver in c("valid", "full")) {
    gid <- if (ver == "valid") (if (gname == "lf_rising") "lf_rising_valid_rho" else "all_valid_rho") else gname
    cls6 <- character(0)
    for (y in c("y2", "y1")) for (p in c("design", "test")) for (cl in CLN) {
      cc <- pcls(pget(p, gid, cl, y, pr))
      if (y == "y2") cls6 <- c(cls6, cc)
      RE <- c(RE, paste("R7", pr, paste(gname, ver, y, p, cl, sep = "|"), cc, sep = ","))
    }
    if (ver == "valid") {
      pos <- switch(pr, "YE-P" = "holds up", "YE-Y0" = "beats Little Falls now", "YE-Y1" = "Edwards Ferry adds")
      neg <- switch(pr, "YE-P" = "does not hold up", "YE-Y0" = "does not beat Little Falls now", "YE-Y1" = "Edwards Ferry does not add")
      if (!(pr == "YE-Y1" && gname == "all")) RE <- c(RE, paste("R7", pr, paste(gname, "valid", "label", sep = "|"), lab3(cls6, pos, neg), sep = ","))
    }
  }
}
OUTF[["readings_ef.csv"]] <- c("reading,subject,detail,value", RE)

# ================================================================ (10) information rows
{
  m1 <- sum(abs((u + 0.5) - floor((u + 0.5) + 0.5)) < 1e-9)
  chk_add("M", "M01_u_round_near", "", sprintf("%.0f", m1), "I")
  m2 <- 0; for (k in c(1.10, 1.2, 1.25, 1.3, 1.4)) m2 <- m2 + sum(abs(u - k * L) < 1e-6)
  chk_add("M", "M02_cap_near", "", sprintf("%.0f", m2), "I")
  r <- u / L; m3 <- 0; for (e in EDGES7) m3 <- m3 + sum(abs(r - e) < 1e-9)
  chk_add("M", "M03_band_edge_near", "", sprintf("%.0f", m3), "I")
  m4 <- sum(!is.na(L6) & abs(L - 1.10 * L6) < 1e-9 * pmax(1.0, L))
  chk_add("M", "M04_lfrise_margin", "", sprintf("%.0f", m4), "I")
  m5 <- 0; m6 <- 0; m7 <- 0; m8 <- 0
  for (rr in list(list(rho, validr), list(RHO2$rho, RHO2$valid))) {
    rh <- rr[[1]]; vl <- rr[[2]]
    x <- L * rh
    m5 <- m5 + sum(rh != 1.0 & abs((x + 0.5) - floor((x + 0.5) + 0.5)) < 1e-9)
    m <- pmin(u, (1.2 * L) * pmax(1.0, rh))
    m6 <- m6 + sum(abs((m + 0.5) - floor((m + 0.5) + 0.5)) < 1e-9)
    for (e in c(1.05, 1.10, 1.20, 1.5, 2.0)) m7 <- m7 + sum(vl & abs(rh - e) < 1e-9)
    m8 <- m8 + sum(abs(u - (1.2 * L) * pmax(1.0, rh)) < 1e-6)
  }
  chk_add("M", "M05_ye_round_near", "", sprintf("%.0f", m5), "I")
  chk_add("M", "M06_cef_round_near", "", sprintf("%.0f", m6), "I")
  chk_add("M", "M07_rho_edge_near", "", sprintf("%.0f", m7), "I")
  chk_add("M", "M08_cap_ef_near_u", "", sprintf("%.0f", m8), "I")
  m9 <- 0
  for (cl in CLN) { K_ <- CK[[cl]]; st <- which(K_$stp == 0 | K_$stp == 9)
    for (T in list(K_$T1raw, K_$T2)) m9 <- m9 + sum(abs(T[st] - 1.2 * L[st]) < 1e-9 * pmax(1.0, L[st])) }
  chk_add("M", "M09_yardstick_cap_near", "", sprintf("%.0f", m9), "I")
  chk_add("I", "I01_old_readings_total", "", paste(sum(a > 2.0, na.rm = TRUE), sum(a == 2.0, na.rm = TRUE), sep = ":"), "I")
  ev <- hf$m[, 4]; evn <- num(ev[ev != ""])
  chk_add("I", "I02_ef_stage_range", "", paste(length(evn), sum(evn < 2.5), sum(evn > 20.0), sep = ":"), "I")
  tn <- tempC[!is.na(tempC)]
  chk_add("I", "I03_tempC_known", "", paste(length(tn), sum(tn <= 10.0), sum(tn <= 0.0), sep = ":"), "I")
  chk_add("I", "I04_fallback_base", "", paste(sum(!validr & pm$design), sum(!validr & pm$test), sep = ":"), "I")
  unread <- sum(!is.na(a) & (is.na(RHO1$S1) | is.na(RHO1$S2)))
  oor <- sum(!is.na(a) & !is.na(RHO1$S1) & !is.na(RHO1$S2) & (!usable(RHO1$S1) | !usable(RHO1$S2)))
  chk_add("I", "I05_fallback_reasons", "", paste(unread, oor, sum(is.na(a)), sum(validr & rho == 1.0 & pm$design), sum(validr & rho == 1.0 & pm$test), sep = ":"), "I")
  chk_add("I", "I07_g15_cef_eq_p", "", sprintf("%.0f", sum(u > 1.2 * L & rho > 1.0 & NUMV$CEF == NUMV$P)), "I")
}
chk_gate("final")

# ================================================================ write outputs
ORDER <- c("row_accounting.csv", "groups.csv", "cells.csv", "years.csv", "paired.csv", "bands.csv", "readings.csv", "groups_ef.csv",
           "cells_ef.csv", "years_ef.csv", "paired_ef.csv", "bands_ef.csv", "cap_failed.csv", "readings_ef.csv")
for (nm in ORDER) writeLines(OUTF[[nm]], file.path(OUT, nm), sep = "\n")
write_checks()
msg("outputs written; checks rows: ", length(CHE$id))

# ================================================================ REPORT.md and README.md
ROWS <- vapply(OUTF[ORDER], function(x) length(x) - 1, 0)
infos <- paste0("- ", CHE$id[CHE$res == "I"], ": ", CHE$got[CHE$res == "I"])
rpt <- c("# Report of the R analyst", "",
  "## What was run", "",
  "`Rscript --vanilla r/run_all.R`, run from the study folder, reads the eight input files of section 2.1 of ANALYSIS_SPEC.md (version 1.3), runs the unit tests and the stopping checks, builds the fifteen output files of section 11 in `r/`. Base R only. All 10,000 bootstrap draws are used. No opinion on any number is stated here.", "",
  "## Row counts", "",
  paste0("- ", ORDER, ": ", fmtI(ROWS)), paste0("- checks.csv: ", length(CHE$id)), "",
  "## Judgment calls", "",
  "- A failing family of checks is written in full, then the run stops (the specification says a failing check stops the run; rows of the family are all computed first).",
  "- The estimate hours of NEW (check B02) are the hours whose `predictedCFS` is non-blank (the other NEW columns are not read, section 2.2).",
  "- R4 rows: for each cell (yardstick, period, clock) the three rows `cond_a`, `cond_b`, `cell` are written together, cells in the order of 8.4.",
  "- `got` of the `S10_fields` check counts malformed field lines plus any difference between the line count of `count.fields` and the row count of the read.",
  "- The first two lines of `boot` are read before the sha check S07 only for unit test U23 (order of work puts the unit tests first).",
  "- In check B05 the number of hours lying in two limbs counts the hours (keys) covered by two or more limbs.",
  "- R `sum()` is used for every sum (arm64 macOS, plain double accumulation, section 3.2).",
  "- Integers are written with `sprintf(\"%.0f\", x)`, which gives the same text as `%d` for whole numbers.", "",
  "## Deviations from the specification", "", "- None.", "",
  "## Checks", "",
  paste0("- rows: ", length(CHE$id), "; pass: ", sum(CHE$res == "P"), "; fail: ", sum(CHE$res == "F"), "; information: ", sum(CHE$res == "I")),
  infos, "")
writeLines(rpt, file.path(OUT, "REPORT.md"), sep = "\n")
writeLines(c("# r/", "", "R implementation (base R only) of ANALYSIS_SPEC.md version 1.3.", "",
             "Run from the study folder `analysis/lf_rule_study_2026-11-28/`:", "",
             "    Rscript --vanilla r/run_all.R", "",
             "It writes the fifteen files of section 11 of the specification, `REPORT.md` and this file into `r/`. A failed stopping check writes only `checks.csv` and exits with status 1. The run takes a number of minutes (the bootstrap dominates)."),
           file.path(OUT, "README.md"), sep = "\n")
msg("done")
