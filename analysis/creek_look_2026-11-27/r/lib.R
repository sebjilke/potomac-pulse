# lib.R -- pure functions for the creek look (specification version 1.2).
# Base R only. Sourced by run_all.R. No file is read or written here.

HOUR <- 3600000.0
CENTER <- 1350000.0
fDR <- 7.3 / 9.1
fN <- 2.3 / 9.1
KSC <- c(floor = 1.0, central = 2.0, ceiling = 2.25)   # k of the three scenarios
NUM_RE <- "^-?[0-9]+(\\.[0-9]+)?$"

w <- function(x) x %in% TRUE              # NA-safe test
rnd <- function(x) floor(x + 0.5)         # the only rounding

# ---- 2.1 time -------------------------------------------------------------
days_from_civil <- function(Y, M, D) {
  y <- Y - ifelse(M <= 2, 1, 0)
  era <- y %/% 400
  yoe <- y - era * 400
  doy <- (153 * (M + ifelse(M > 2, -3, 9)) + 2) %/% 5 + D - 1
  doe <- yoe * 365 + yoe %/% 4 - yoe %/% 100 + doy
  era * 146097 + doe - 719468
}
hour_key <- function(s) {
  Y <- as.numeric(substr(s, 1, 4)); M <- as.numeric(substr(s, 6, 7))
  D <- as.numeric(substr(s, 9, 10)); HH <- as.numeric(substr(s, 12, 13))
  days_from_civil(Y, M, D) * 24 + HH
}
epoch_ms <- function(s) {
  Y <- as.numeric(substr(s, 1, 4)); M <- as.numeric(substr(s, 6, 7))
  D <- as.numeric(substr(s, 9, 10)); HH <- as.numeric(substr(s, 12, 13))
  MM <- as.numeric(substr(s, 15, 16))
  long <- nchar(s) >= 20
  SS <- ifelse(long, as.numeric(substr(s, 18, 19)), 0)
  mmm <- ifelse(long, as.numeric(substr(s, 21, 23)), 0)
  days <- days_from_civil(Y, M, D)
  (days * 86400 + HH * 3600 + MM * 60 + SS) * 1000 + mmm
}
ms_to_text <- function(x) {
  out <- rep("", length(x)); ok <- !is.na(x)
  if (!any(ok)) return(out)
  r <- floor(x[ok] + 0.5)
  days <- r %/% 86400000
  rem <- r - days * 86400000
  HH <- rem %/% 3600000; MM <- (rem %% 3600000) %/% 60000
  SS <- (rem %% 60000) %/% 1000; mmm <- rem %% 1000
  z <- days + 719468; era <- z %/% 146097; doe <- z - era * 146097
  yoe <- (doe - doe %/% 1460 + doe %/% 36524 - doe %/% 146096) %/% 365
  y <- yoe + era * 400
  doy <- doe - (365 * yoe + yoe %/% 4 - yoe %/% 100)
  mp <- (5 * doy + 2) %/% 153
  d <- doy - (153 * mp + 2) %/% 5 + 1
  m <- mp + ifelse(mp < 10, 3, -9)
  y <- y + ifelse(m <= 2, 1, 0)
  out[ok] <- sprintf("%04d-%02d-%02dT%02d:%02d:%02d.%03dZ", as.integer(y), as.integer(m),
                     as.integer(d), as.integer(HH), as.integer(MM), as.integer(SS), as.integer(mmm))
  out
}
period_of <- function(ts) {
  ifelse(ts < "2012-12-01T00:00:00.000Z", "burnin",
         ifelse(ts < "2020-01-01T00:00:00.000Z", "design", "test"))
}
month_index <- function(ts, period) {
  Y <- as.numeric(substr(ts, 1, 4)); M <- as.numeric(substr(ts, 6, 7))
  ifelse(period == "design", (Y * 12 + M) - (2012 * 12 + 12),
         ifelse(period == "test", (Y * 12 + M) - (2020 * 12 + 1), NA_real_))
}

# ---- formatting -----------------------------------------------------------
fmtD <- function(x) {
  out <- rep("", length(x)); ok <- !is.na(x)
  if (any(ok)) {
    s <- sprintf("%.6f", x[ok]); s[s == "-0.000000"] <- "0.000000"; out[ok] <- s
  }
  out
}
fmtI <- function(x) {
  out <- rep("", length(x)); ok <- !is.na(x)
  if (any(ok)) out[ok] <- sprintf("%d", as.integer(x[ok]))
  out
}
mic <- function(s) {
  if (s == "-0.000000") s <- "0.000000"
  as.numeric(sub(".", "", s, fixed = TRUE))
}

# ---- 2.2 sums, medians, percentiles ---------------------------------------
med <- function(x) {
  xs <- sort(x); n <- length(xs)
  if (n %% 2 == 1) xs[(n + 1) / 2] else (xs[n / 2] + xs[n / 2 + 1]) / 2.0
}
pct <- function(x, p) {
  xs <- sort(x); m <- length(xs)
  pos <- (m - 1) * p; i <- floor(pos); frac <- pos - i
  if (i + 1 > m - 1) xs[i + 1] else xs[i + 1] + frac * (xs[i + 2] - xs[i + 1])
}

# ---- 2.3 hourly maps ------------------------------------------------------
make_map <- function(ms, vals) {
  keys <- ms / HOUR
  K0h <- keys[1]
  n <- keys[length(keys)] - K0h + 1
  v <- rep(NA_real_, n)
  v[keys - K0h + 1] <- vals
  list(v = v, K0h = K0h, n = n)
}
mapget <- function(map, key) {               # the one look-up: absent -> NA
  idx <- key - map$K0h + 1
  res <- rep(NA_real_, length(key))
  ok <- !is.na(idx) & idx >= 1 & idx <= map$n
  res[ok] <- map$v[idx[ok]]
  res
}
Hread <- function(map, tau) {
  res <- rep(NA_real_, length(tau))
  lo0 <- floor((tau - CENTER) / HOUR) * HOUR
  cLo <- lo0 + CENTER
  cHi <- lo0 + HOUR + CENTER
  k <- lo0 / HOUR
  lo <- mapget(map, k)
  hi <- mapget(map, k + 1)
  both <- !is.na(lo) & !is.na(hi)
  res[both] <- (lo + (hi - lo) * ((tau - cLo) / HOUR))[both]
  c2 <- !both & !is.na(lo) & w((tau - cLo) <= HOUR)
  res[c2] <- lo[c2]
  c3 <- !both & !c2 & !is.na(hi) & w((cHi - tau) <= HOUR)
  res[c3] <- hi[c3]
  res
}
in_range <- function(v) !is.na(v) & v >= 500.0 & v <= 500000.0

# ---- 2.4 event series -----------------------------------------------------
Eread <- function(S, x) {
  res <- rep(NA_real_, length(x)); nr <- length(S$r)
  ok <- !is.na(x) & x >= S$r[1] & x <= S$r[nr]
  if (!any(ok)) return(res)
  xv <- x[ok]
  j <- findInterval(xv, S$r)
  rj <- S$r[j]; vj <- S$v[j]
  out <- rep(NA_real_, length(xv))
  exact <- rj == xv
  out[exact] <- vj[exact]
  ne <- which(!exact)
  if (length(ne) > 0) {
    j2 <- j[ne] + 1
    gap <- S$r[j2] - S$r[j[ne]]
    good <- gap <= 3600000.0
    idx <- ne[good]
    out[idx] <- vj[idx] + (S$v[j2[good]] - vj[idx]) * ((xv[idx] - rj[idx]) / gap[good])
  }
  res[ok] <- out
  res
}

# ---- 2.5 clock, timing, B -------------------------------------------------
clock_base <- function(Q) {
  Qc <- pmin(pmax(Q, 1400.0), 20000.0)
  98.2 * Qc^-0.3935
}
clock_c <- function(Q, which) {
  cl <- clock_base(Q)
  if (which == "central") cl else if (which == "long") 1.23 * cl else 0.30 * cl
}
lag_dr <- function(c) (fDR * c) * 3600000.0
lag_n <- function(c) (fN * c) * 3600000.0
combine_B <- function(Fd, Fn, sc) {
  if (sc == "floor") Fd else Fd + (KSC[[sc]] - 1.0) * Fn
}
B_gen <- function(Ffun, Nfun, tau, c, sc) {      # generic: functions of a time vector
  xDR <- tau - lag_dr(c)
  Fd <- Ffun(xDR)
  if (sc == "floor") return(Fd)
  xN <- tau - lag_n(c)
  combine_B(Fd, Nfun(xN), sc)
}

# ---- 2.6 truths, errors, floor -------------------------------------------
err <- function(x, T) ((x - T) / T) * 100.0
m24_rec <- function(map, tau) {
  qhi <- floor((tau - 1350000.0) / 3600000.0)
  m <- rep(NA_real_, length(tau))
  for (j in 0:23) {
    v <- mapget(map, qhi - j)
    upd <- !is.na(v) & (is.na(m) | v < m)
    m[upd] <- v[upd]
  }
  m
}
m24_ev <- function(S, tau) {
  vapply(tau, function(tt) {
    if (is.na(tt)) return(NA_real_)
    sel <- S$r > tt - 86400000.0 & S$r <= tt
    if (!any(sel)) NA_real_ else min(S$v[sel])
  }, 0.0)
}
floor_state <- function(Tf, m24) {
  st <- rep("na", length(Tf))
  ok <- !is.na(Tf)
  st[ok & Tf <= 0.0] <- "impossible"
  pos <- ok & Tf > 0.0
  st[pos & is.na(m24)] <- "unknown"
  st[pos & !is.na(m24) & w(Tf >= m24)] <- "ok"
  st[pos & !is.na(m24) & w(Tf < m24)] <- "break"
  st
}
cap_calc <- function(rawUnc, corrUsed, L) {
  u <- rawUnc - corrUsed
  list(u = u, capped = u > 1.2 * L, precap = floor(u + 0.5),
       shown = floor(pmin(u, 1.2 * L) + 0.5))
}

# ---- 7.5 classes ----------------------------------------------------------
class_hour <- function(e_lf, e_falls, state) {
  cl <- rep("", length(e_lf))
  bl <- e_lf <= -15.0
  cl[bl & e_falls <= -15.0] <- "stays_low"
  cl[bl & e_falls >= 15.0] <- "turns_high"
  wi <- bl & e_falls > -15.0 & e_falls < 15.0
  cl[wi & state == "ok"] <- "explained"
  cl[wi & state != "ok"] <- "within_breaks_floor"
  cl
}

# ---- 7.8 volume check -----------------------------------------------------
S_vol <- function(x) {
  xs <- x[!is.na(x)]
  if (length(xs) == 0) return(list(present = 0, S = NA_real_))
  list(present = length(xs), S = sum(pmax(0.0, xs - xs[1])))
}
enough_data <- function(present, n_hours) present >= 0.9 * n_hours

# ---- 4.4 placebos ---------------------------------------------------------
p1_build <- function(map) {
  lo <- map$K0h - 1000
  hi <- map$K0h + map$n - 1 + 1000
  keys <- seq(lo, hi, by = 1)
  vv <- mapget(map, keys)
  nk <- length(keys)
  present <- !is.na(vv)
  cs <- c(0, cumsum(present))
  out <- rep(NA_real_, nk)
  for (i in seq_len(nk)) {
    a <- max(1, i - 719)
    np <- cs[i + 1] - cs[a]
    if (np >= 360) {
      x <- vv[a:i]; x <- x[!is.na(x)]
      out[i] <- med(x)
    }
  }
  list(v = out, lo = lo, nk = nk)
}
p1_get <- function(p1, x) {
  q <- floor((x - 1350000.0) / 3600000.0)
  idx <- q - p1$lo + 1
  res <- rep(NA_real_, length(x))
  ok <- !is.na(idx) & idx >= 1 & idx <= p1$nk
  res[ok] <- p1$v[idx[ok]]
  res
}

# ---- 7.4 resampling -------------------------------------------------------
boot_block <- function(n, B) (n * B) %/% 1e12
draw_num_den <- function(Cmat, S, N) {          # Cmat: draws x B counts
  num <- rep(0, nrow(Cmat)); den <- rep(0, nrow(Cmat))
  for (j in seq_len(ncol(Cmat))) {
    num <- num + Cmat[, j] * S[j]
    den <- den + Cmat[, j] * N[j]
  }
  list(num = num, den = den)
}

# ---- 6.2 dead shape -------------------------------------------------------
Ndead_fn <- function(DR0, s, Dead0, dead) DR0 + s * pmax(0.0, dead - Dead0)

# ---- 6.5 classification ---------------------------------------------------
a5_class <- function(Q, TLF, B, tau, x0, xend, P0) {
  miss <- is.na(Q) | is.na(TLF) | is.na(B) | is.na(tau)
  outside <- !miss & (tau < x0 | tau > xend)
  ev <- !miss & !outside
  Tf <- TLF - B
  below <- ev & w(Tf < P0)
  list(n_missing = sum(miss), n_outside = sum(outside), n_eval = sum(ev), n_below = sum(below))
}

# ---- 8 reading rule -------------------------------------------------------
shares_net <- function(n_bl, n_expl, n_bl1, n_expl1, n_bl2, n_expl2) {
  sh <- function(a, b) if (is.na(b) || b == 0) NA_real_ else (100.0 * a) / b
  e <- sh(n_expl, n_bl); p1 <- sh(n_expl1, n_bl1); p2 <- sh(n_expl2, n_bl2)
  net <- if (is.na(e) || is.na(p1) || is.na(p2)) NA_real_ else e - max(p1, p2)
  list(e = e, p1 = p1, p2 = p2, net = net)
}
mic_or_na <- function(s) if (is.na(s) || s == "") NA_real_ else mic(s)
label_main <- function(nf, nc) {                 # nf, nc: 3 written strings each ("" = blank)
  mf <- vapply(nf, mic_or_na, 0.0); mc <- vapply(nc, mic_or_na, 0.0)
  large <- !any(is.na(mf)) && all(mf >= 25000000)
  small <- !any(is.na(mc)) && all(mc < 10000000)
  lab <- if (large) "large" else if (small) "small" else
    if (!any(is.na(mf)) && !any(is.na(mc))) "in between" else "undefined"
  list(label = lab, both = large && small)
}
label_pair <- function(k1, k2) {                 # written strings
  m1 <- mic_or_na(k1); m2 <- mic_or_na(k2)
  large <- !is.na(m1) && m1 >= 25000000
  small <- !is.na(m2) && m2 < 10000000
  if (large) "large" else if (small) "small" else
    if (!is.na(m1) && !is.na(m2)) "in between" else "undefined"
}

# ---- groups ---------------------------------------------------------------
creek_cmp <- function(DRx, TLF) !is.na(DRx) & w(DRx >= 0.05 * TLF)
is_creek_hour <- function(DRx, TLF) in_range(TLF) & creek_cmp(DRx, TLF)
is_falls_rising <- function(Tc, Tc6) !is.na(Tc) & !is.na(Tc6) & w(Tc >= 1.10 * Tc6)

# ---- csv helpers ----------------------------------------------------------
split_lines <- function(lines) {
  parts <- strsplit(paste0(lines, "X"), ",", fixed = TRUE)
  lapply(parts, function(p) {
    n <- length(p)
    if (n == 0) return(p)
    p[n] <- substr(p[n], 1, nchar(p[n]) - 1)
    p
  })
}
get_col <- function(parts, j) {
  vapply(parts, function(p) if (length(p) >= j) p[j] else NA_character_, "")
}
read_text_lines <- function(path) {
  txt <- readChar(path, file.size(path), useBytes = TRUE)
  txt <- sub("^[ \t\r\n]+", "", txt); txt <- sub("[ \t\r\n]+$", "", txt)
  strsplit(txt, "\n", fixed = TRUE)[[1]]
}
sha_str <- function(path) paste0(unname(tools::sha256sum(path)), ":", file.size(path))
