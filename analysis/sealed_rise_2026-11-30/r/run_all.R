Sys.setlocale("LC_COLLATE", "C")

stopf <- function(msg) stop(msg, call. = FALSE)

# ---------------------------------------------------------------- formatting
fI <- function(x) {
  if (is.na(x)) return("")
  if (!is.finite(x)) stopf("non-finite I")
  if (x != floor(x)) stopf(paste0("I value not whole: ", sprintf("%.6f", x)))
  if (x == 0) return("0")
  sprintf("%.0f", x)
}
fB <- function(x) fI(as.numeric(x))
fD <- function(x) {
  if (is.na(x)) return("")
  if (!is.finite(x)) stopf("non-finite D")
  s <- sprintf("%.6f", x)
  if (s == "-0.000000") return("0.000000")
  s
}

# ---------------------------------------------------------------- time
days_from_civil <- function(Y, M, D) {
  y <- Y - (if (M <= 2) 1 else 0)
  era <- y %/% 400
  yoe <- y - era * 400
  mm <- if (M <= 2) M + 9 else M - 3
  doy <- (153 * mm + 2) %/% 5 + D - 1
  doe <- yoe * 365 + yoe %/% 4 - yoe %/% 100 + doy
  era * 146097 + doe - 719468
}
tparse <- function(s) {
  if (is.na(s) || nchar(s) < 23) stopf(paste0("bad time string: ", s))
  Y <- as.numeric(substr(s, 1, 4)); M <- as.numeric(substr(s, 6, 7))
  D <- as.numeric(substr(s, 9, 10)); HH <- as.numeric(substr(s, 12, 13))
  MM <- as.numeric(substr(s, 15, 16)); SS <- as.numeric(substr(s, 18, 19))
  mmm <- as.numeric(substr(s, 21, 23))
  if (any(is.na(c(Y, M, D, HH, MM, SS, mmm)))) stopf(paste0("bad time string: ", s))
  days <- days_from_civil(Y, M, D)
  ms <- ((days * 86400 + HH * 3600 + MM * 60 + SS) * 1000) + mmm
  list(ms = ms, days = days, hh = HH)
}
epoch_ms <- function(s) tparse(s)$ms
civil_from_days <- function(days) {
  z <- days + 719468
  era <- z %/% 146097
  doe <- z - era * 146097
  yoe <- (doe - doe %/% 1460 + doe %/% 36524 - doe %/% 146096) %/% 365
  y <- yoe + era * 400
  doy <- doe - (365 * yoe + yoe %/% 4 - yoe %/% 100)
  mp <- (5 * doy + 2) %/% 153
  d <- doy - (153 * mp + 2) %/% 5 + 1
  mo <- if (mp < 10) mp + 3 else mp - 9
  if (mo <= 2) y <- y + 1
  c(y, mo, d)
}
iso_of <- function(x) {
  m <- floor(x)
  ms <- m %% 86400000
  days <- m %/% 86400000
  HH <- ms %/% 3600000
  MM <- (ms %% 3600000) %/% 60000
  SS <- (ms %% 60000) %/% 1000
  mmm <- ms %% 1000
  cv <- civil_from_days(days)
  sprintf("%04.0f-%02.0f-%02.0fT%02.0f:%02.0f:%02.0f.%03.0fZ",
          cv[1], cv[2], cv[3], HH, MM, SS, mmm)
}
hour_name_of_key <- function(key) {
  days <- key %/% 24
  hh <- key %% 24
  cv <- civil_from_days(days)
  sprintf("%04.0f-%02.0f-%02.0fT%02.0f", cv[1], cv[2], cv[3], hh)
}

SEEN_MS <- epoch_ms("2026-11-29T01:50:00.000Z")
FALL_START_MS <- epoch_ms("2026-11-28T12:00:00.000Z")
FALL_END_MS <- epoch_ms("2026-11-30T18:00:00.000Z")
FALL_CUT_MS <- epoch_ms("2026-11-30T00:00:00.000Z")

rnd <- function(x) floor(x + 0.5)

# ---------------------------------------------------------------- csv reading
read_csv <- function(path) {
  lines <- readLines(path, warn = FALSE)
  lines <- sub("\r$", "", lines)
  if (length(lines) < 1) stopf("empty file")
  if (any(lines == "")) stopf(paste0("empty line in ", path))
  split1 <- function(line) {
    f <- strsplit(paste0(line, "x"), ",", fixed = TRUE)[[1]]
    n <- length(f)
    f[n] <- substr(f[n], 1, nchar(f[n]) - 1)
    f
  }
  hdr <- split1(lines[1])
  rows <- lapply(lines[-1], split1)
  for (r in rows) if (length(r) != length(hdr)) stopf(paste0("field count in ", path))
  out <- list()
  for (j in seq_along(hdr)) out[[hdr[j]]] <- vapply(rows, function(r) r[j], "")
  out$.n <- length(rows)
  out
}

# ---------------------------------------------------------------- series
at <- function(arr, i) {
  if (i < 1 || i > length(arr)) return(NA_real_)
  arr[i]
}
build_series <- function(rd, site, par) {
  sel <- rd$site == site & rd$parameter == par & rd$value != ""
  r <- as.numeric(rd$t_ms[sel]); v <- as.numeric(rd$value[sel])
  if (any(is.na(r)) || any(is.na(v))) stopf("bad reading number")
  o <- order(r)
  r <- r[o]; v <- v[o]
  if (any(duplicated(r))) stopf("duplicate r in series")
  list(r = r, v = v)
}
Xexact <- function(S, x) {
  m <- which(S$r == x)
  if (length(m) == 0) return(NA_real_)
  at(S$v, m[1])
}
Rd <- function(S, x) {
  n <- length(S$r)
  if (n == 0) return(NA_real_)
  m <- which(S$r == x)
  if (length(m) > 0) return(at(S$v, m[1]))
  if (x < at(S$r, 1) || x > at(S$r, n)) return(NA_real_)
  j <- sum(S$r < x)
  r1 <- at(S$r, j); r2 <- at(S$r, j + 1)
  if (is.na(r1) || is.na(r2)) return(NA_real_)
  if ((r2 - r1) > 3600000.0) return(NA_real_)
  v1 <- at(S$v, j); v2 <- at(S$v, j + 1)
  v1 + ((v2 - v1) * ((x - r1) / (r2 - r1)))
}

# ---------------------------------------------------------------- load
lg <- read_csv("data/tick_log_rise.csv")
rd <- read_csv("data/readings_rise.csv")
ord <- order(lg$tick, method = "radix")
for (nm in setdiff(names(lg), ".n")) lg[[nm]] <- lg[[nm]][ord]
NL <- lg$.n

LF <- build_series(rd, "01646500", "00060")
DR <- build_series(rd, "01646000", "00060")
EF <- build_series(rd, "01644148", "00065")

num <- function(s) if (s == "") NA_real_ else as.numeric(s)

for (i in seq_len(NL)) {
  if (lg$out[i] == "predicted") {
    for (f in c("lf_q", "lf_qT", "corr_unc", "ceil_lim", "ceil_bound", "final_cfs"))
      if (lg[[f]][i] == "") stopf(paste0("empty ", f, " on predicted row ", lg$tick[i]))
    if (!(lg$ceil_bound[i] %in% c("true", "false"))) stopf("ceil_bound")
  }
}

part_of <- function(h) {
  if (h >= "2026-11-28T12" && h <= "2026-11-30T12") return("main")
  if (h >= "2026-11-28T09" && h <= "2026-11-28T11") return("main_lead")
  if (h >= "2026-11-26T12" && h <= "2026-11-27T18") return("creek")
  if (h >= "2026-11-26T09" && h <= "2026-11-26T11") return("creek_lead")
  stopf(paste0("hour in no window: ", h))
}
win_of_part <- function(p) if (p %in% c("main", "main_lead")) "main" else "creek"

hname <- substr(lg$tick, 1, 13)
tms <- numeric(NL); hkey <- numeric(NL)
for (i in seq_len(NL)) {
  tp <- tparse(lg$tick[i])
  tms[i] <- tp$ms; hkey[i] <- tp$days * 24 + tp$hh
}
part <- vapply(hname, part_of, "")

runenv <- new.env()
kept <- logical(NL)
left <- list()  # rows: window, hour, tick, clock, reason
add_left <- function(w, h, tk, cl, rs) left[[length(left) + 1]] <<- c(w, h, tk, cl, rs)
seen_h <- new.env()
for (i in seq_len(NL)) {
  if (exists(hname[i], envir = seen_h, inherits = FALSE)) {
    add_left(win_of_part(part[i]), hname[i], lg$tick[i], "", "duplicate_hour")
  } else {
    assign(hname[i], TRUE, envir = seen_h)
    kept[i] <- TRUE
    assign(sprintf("%.0f", hkey[i]), i, envir = runenv)
  }
}
run_of_key <- function(k) {
  nm <- sprintf("%.0f", k)
  if (exists(nm, envir = runenv, inherits = FALSE)) get(nm, envir = runenv) else NA_real_
}

# expected hours
k0 <- function(s) { tp <- tparse(paste0(s, ":00:00.000Z")); tp$days * 24 + tp$hh }
exp_list <- list(list("main", k0("2026-11-28T09"), k0("2026-11-30T12")),
                 list("creek", k0("2026-11-26T09"), k0("2026-11-27T18")))
for (e in exp_list) {
  for (k in seq(e[[2]], e[[3]])) {
    if (is.na(run_of_key(k))) add_left(e[[1]], hour_name_of_key(k), "", "", "no_log_row")
  }
}

# ---------------------------------------------------------------- runs
clock_names <- c("central", "long", "short")
cell_ids <- c("y1_central", "y1_long", "y1_short", "y2_central", "y2_long", "y2_short")
num_names <- c("P", "N", "Y0", "Y1", "YE", "CEF", "C125", "F0")

W <- list()
for (wn in c("main", "creek")) {
  idx <- which(kept & part == wn)
  for (i in idx) {
    r <- list(win = wn, hour = hname[i], tick = lg$tick[i], t = tms[i], out = lg$out[i],
              known = as.numeric(hname[i] %in% c("2026-11-28T12", "2026-11-28T13", "2026-11-28T20")),
              est = (lg$out[i] == "predicted"))
    if (!r$est) {
      add_left(wn, hname[i], lg$tick[i], "", "no_estimate")
      W[[length(W) + 1]] <- r
      next
    }
    L <- as.numeric(lg$lf_q[i]); u <- as.numeric(lg$corr_unc[i]); cap <- as.numeric(lg$ceil_lim[i])
    lfqT <- as.numeric(lg$lf_qT[i])
    capped <- if (lg$ceil_bound[i] == "true") 1 else 0
    L3 <- NA_real_
    j3 <- run_of_key(hkey[i] - 3)
    if (!is.na(j3)) { if (lg$lf_q[j3] != "") L3 <- as.numeric(lg$lf_q[j3]) }
    rising <- if (!is.na(L3) && L > L3) 1 else 0
    Qc <- min(max(L, 1400.0), 20000.0)
    c0 <- 98.2 * (Qc^(-0.3935))
    cs <- c(c0, 1.23 * c0, 0.30 * c0)
    a <- (r$t - lfqT) / 3600000.0
    P <- as.numeric(lg$final_cfs[i])
    N <- rnd(u)
    Y0 <- rnd(L)
    Y1 <- if (is.na(L3)) Y0 else rnd(L + max(0.0, ((L - L3) / 3.0) * (c0 + a)))
    C125 <- rnd(min(u, 1.25 * L))
    F0 <- max(P, Y0)
    Qe <- min(max(L, 1400.0), 12050.0)
    lag <- exp(5.268869 + ((-0.352907) * log(Qe)))
    tauS1 <- r$t - ((0.64 * lag) * 3600000.0)
    tauS2 <- lfqT - (lag * 3600000.0)
    S1 <- Rd(EF, tauS1); S2 <- Rd(EF, tauS2)
    tc <- lg$in_tC[i]
    k <- if (tc != "" && as.numeric(tc) <= 10.0) 2.36 else 2.46
    us <- function(v) !is.na(v) && v >= 2.5 && v <= 20.0
    if (!is.na(S1) && !is.na(S2) && us(S1) && us(S2)) {
      rho <- (S1 / S2)^k; fb <- 0
    } else { rho <- 1.0; fb <- 1 }
    YE <- rnd(L * rho)
    CEF <- rnd(min(u, (1.2 * L) * max(1.0, rho)))
    r <- c(r, list(L = L, u = u, cap = cap, capped = capped, L3 = L3, rising = rising,
                   c0 = c0, cs = cs, a = a, P = P, N = N, Y0 = Y0, Y1 = Y1, C125 = C125,
                   F0 = F0, lag = lag, S1 = S1, S2 = S2, k = k, rho = rho, fb = fb,
                   YE = YE, CEF = CEF))
    clk <- list()
    lf_r_last <- LF$r[length(LF$r)]
    for (ci in 1:3) {
      cc <- cs[ci]
      tq <- r$t + (cc * 3600000.0)
      xdr <- tq - (((7.3 / 9.1) * cc) * 3600000.0)
      seen <- if (wn == "main") (if (tq <= SEEN_MS) 1 else 0) else 1
      y1 <- Rd(LF, tq); Dv <- Rd(DR, xdr)
      y2 <- if (!is.na(y1) && !is.na(Dv)) y1 - Dv else NA_real_
      in_ok <- !is.na(y1) && (y1 >= 500.0 && y1 <= 500000.0) && !is.na(y2) && y2 > 0.0
      reason <- ""
      if (!in_ok) {
        if (tq > lf_r_last) reason <- "no_yardstick"
        else if (is.na(y1)) reason <- "y1_missing"
        else if (!(y1 >= 500.0 && y1 <= 500000.0)) reason <- "y1_out_of_range"
        else if (is.na(Dv)) reason <- "dr_missing"
        else reason <- "y2_not_above_zero"
        add_left(wn, hname[i], lg$tick[i], clock_names[ci], reason)
      }
      clk[[ci]] <- list(c = cc, tq = tq, xdr = xdr, seen = seen, y1 = y1, Dv = Dv, y2 = y2,
                        in_set = if (in_ok) 1 else 0, reason = reason)
    }
    r$clk <- clk
    W[[length(W) + 1]] <- r
  }
}

# ---------------------------------------------------------------- cell records
RC <- list()
cls_at <- function(eP, eN, q) {
  off <- function(e) (e <= -q) || (e >= q)
  pO <- off(eP); nO <- off(eN)
  if (!pO && !nO) "both_within" else if (nO && !pO) "rescued" else if (pO && !nO) "spoiled" else "both_off"
}
for (r in W) {
  if (!r$est) next
  for (ce in 1:6) {
    ys <- if (ce <= 3) 1 else 2
    ci <- ((ce - 1) %% 3) + 1
    cl <- r$clk[[ci]]
    rc <- list(win = r$win, hour = r$hour, tick = r$tick, ce = ce, ys = ys, ci = ci,
               in_set = cl$in_set, seen = cl$seen, cap = r$cap, capped = r$capped, rising = r$rising)
    if (cl$in_set == 1) {
      T <- if (ys == 1) cl$y1 else cl$y2
      nums <- c(r$P, r$N, r$Y0, r$Y1, r$YE, r$CEF, r$C125, r$F0)
      e <- numeric(8)
      for (q in 1:8) e[q] <- ((nums[q] - T) / T) * 100.0
      rc$T <- T; rc$nums <- nums; rc$e <- e
      rc$excess <- if (T > r$cap) ((T - r$cap) / r$cap) * 100.0 else NA_real_
      rc$above <- T > r$cap
      if (r$capped == 1) {
        dP <- abs(r$P - T); dN <- abs(r$N - T)
        rc$nearer <- if (dP < dN) "P" else if (dN < dP) "N" else "tie"
        rc$atb <- if (T <= r$cap) 1 else 0
        rc$cls15 <- cls_at(e[1], e[2], 15.0)
        rc$sideP <- if (e[1] <= -15.0) "low" else if (e[1] >= 15.0) "high" else ""
        rc$sideN <- if (e[2] <= -15.0) "low" else if (e[2] >= 15.0) "high" else ""
      }
    }
    RC[[length(RC) + 1]] <- rc
  }
}

in_the_set <- function(rc, s) {
  if (rc$in_set != 1) return(FALSE)
  if (s == "all") TRUE else if (s == "seen") rc$seen == 1 else rc$seen == 0
}
sel <- function(win, ce, s, cappedonly) {
  Filter(function(rc) rc$win == win && rc$ce == ce && in_the_set(rc, s) &&
           (!cappedonly || rc$capped == 1), RC)
}
set_ids <- c("all", "seen", "not_seen")

# ---------------------------------------------------------------- output helpers
tables <- list()
mk <- function(name, header, rows) {
  text <- paste0(paste(header, collapse = ","), "\n")
  if (length(rows) > 0)
    text <- paste0(text, paste(vapply(rows, function(x) paste(x, collapse = ","), ""), collapse = "\n"), "\n")
  writeBin(charToRaw(text), file.path("r", name))
}

# 8.1 runs
hdr1 <- c("window", "hour", "tick", "t_ms", "out", "known_app", "L", "age_h", "L3", "c0", "c_central",
          "c_long", "c_short", "P", "N", "cap", "capped", "rising", "Y0", "Y1", "lag", "S1", "S2", "k",
          "rho", "rho_fallback", "YE", "CEF", "C125", "F0", "lf1_central", "lf1_long", "lf1_short")
rows1 <- list()
for (r in W) {
  if (!r$est) {
    row <- rep("", length(hdr1)); names(row) <- hdr1
    row["window"] <- r$win; row["hour"] <- r$hour; row["tick"] <- r$tick
    row["t_ms"] <- fI(r$t); row["out"] <- r$out; row["known_app"] <- fB(r$known)
    rows1[[length(rows1) + 1]] <- unname(row)
  } else {
    rows1[[length(rows1) + 1]] <- c(r$win, r$hour, r$tick, fI(r$t), r$out, fB(r$known), fI(r$L),
      fD(r$a), fI(r$L3), fD(r$c0), fD(r$cs[1]), fD(r$cs[2]), fD(r$cs[3]), fI(r$P), fI(r$N),
      fD(r$cap), fB(r$capped), fB(r$rising), fI(r$Y0), fI(r$Y1), fD(r$lag), fD(r$S1), fD(r$S2),
      fD(r$k), fD(r$rho), fB(r$fb), fI(r$YE), fI(r$CEF), fI(r$C125), fI(r$F0),
      fD(r$clk[[1]]$y1), fD(r$clk[[2]]$y1), fD(r$clk[[3]]$y1))
  }
}
mk("runs.csv", hdr1, rows1)

# 8.2 cells
hdr2 <- c("window", "hour", "cell", "yardstick", "clock", "c_h", "tq_ms", "tq_iso", "seen", "dr_ms",
          "dr_iso", "D", "y1", "y2", "in_set", "reason", "T", "e_P", "e_N", "e_Y0", "e_Y1", "e_YE",
          "e_CEF", "e_C125", "e_F0", "capped", "rising", "excess_pct", "nearer", "at_or_below_cap",
          "class15", "side_P", "side_N")
rows2 <- list()
for (r in W) {
  for (ce in 1:6) {
    ys <- if (ce <= 3) 1 else 2
    ci <- ((ce - 1) %% 3) + 1
    row <- rep("", length(hdr2)); names(row) <- hdr2
    row["window"] <- r$win; row["hour"] <- r$hour; row["cell"] <- cell_ids[ce]
    row["yardstick"] <- fI(ys); row["clock"] <- clock_names[ci]
    if (!r$est) {
      row["in_set"] <- "0"; row["reason"] <- "no_estimate"
    } else {
      cl <- r$clk[[ci]]
      row["c_h"] <- fD(cl$c); row["tq_ms"] <- fD(cl$tq); row["tq_iso"] <- iso_of(cl$tq)
      row["seen"] <- fB(cl$seen); row["dr_ms"] <- fD(cl$xdr); row["dr_iso"] <- iso_of(cl$xdr)
      row["D"] <- fD(cl$Dv); row["y1"] <- fD(cl$y1); row["y2"] <- fD(cl$y2)
      row["in_set"] <- fB(cl$in_set); row["reason"] <- cl$reason
      row["capped"] <- fB(r$capped); row["rising"] <- fB(r$rising)
      if (cl$in_set == 1) {
        T <- if (ys == 1) cl$y1 else cl$y2
        row["T"] <- fD(T)
        nums <- c(r$P, r$N, r$Y0, r$Y1, r$YE, r$CEF, r$C125, r$F0)
        for (q in 1:8) row[paste0("e_", num_names[q])] <- fD(((nums[q] - T) / T) * 100.0)
        if (T > r$cap) row["excess_pct"] <- fD(((T - r$cap) / r$cap) * 100.0)
        if (r$capped == 1) {
          dP <- abs(r$P - T); dN <- abs(r$N - T)
          row["nearer"] <- if (dP < dN) "P" else if (dN < dP) "N" else "tie"
          row["at_or_below_cap"] <- fB(if (T <= r$cap) 1 else 0)
          eP <- ((r$P - T) / T) * 100.0; eN <- ((r$N - T) / T) * 100.0
          row["class15"] <- cls_at(eP, eN, 15.0)
          row["side_P"] <- if (eP <= -15.0) "low" else if (eP >= 15.0) "high" else ""
          row["side_N"] <- if (eN <= -15.0) "low" else if (eN >= 15.0) "high" else ""
        }
      }
    }
    rows2[[length(rows2) + 1]] <- unname(row)
  }
}
mk("cells.csv", hdr2, rows2)

# 8.3 counts_a and 8.7 labels
grp_names <- c("all", "below", "above", "rising", "rising_below", "rising_above")
grp_pick <- function(rcs, g) {
  Filter(function(rc) {
    switch(g,
      all = TRUE,
      below = rc$atb == 1,
      above = rc$atb == 0,
      rising = rc$rising == 1,
      rising_below = rc$rising == 1 && rc$atb == 1,
      rising_above = rc$rising == 1 && rc$atb == 0)
  }, rcs)
}
cnt_nearer <- function(rcs) {
  A <- 0; B <- 0; tie <- 0
  for (rc in rcs) {
    if (rc$nearer == "P") A <- A + 1 else if (rc$nearer == "N") B <- B + 1 else tie <- tie + 1
  }
  c(length(rcs), A, B, tie)
}
rows3 <- list()
for (s in set_ids) for (ce in 1:6) {
  base <- sel("main", ce, s, TRUE)
  for (g in grp_names) {
    v <- cnt_nearer(grp_pick(base, g))
    rows3[[length(rows3) + 1]] <- c(s, cell_ids[ce], g, fI(v[1]), fI(v[2]), fI(v[3]), fI(v[4]))
  }
}
mk("counts_a.csv", c("set", "cell", "group", "n", "A", "B", "tie"), rows3)

# 8.4 counts_class
rows4 <- list()
for (s in set_ids) for (ce in 1:6) {
  base <- sel("main", ce, s, TRUE)
  for (q in c(15.0, 10.0, 25.0)) {
    cc <- c(both_within = 0, rescued = 0, spoiled = 0, both_off = 0)
    pl <- 0; ph <- 0; nl <- 0; nh <- 0
    for (rc in base) {
      k <- cls_at(rc$e[1], rc$e[2], q)
      cc[k] <- cc[k] + 1
      if (rc$e[1] <= -q) pl <- pl + 1
      if (rc$e[1] >= q) ph <- ph + 1
      if (rc$e[2] <= -q) nl <- nl + 1
      if (rc$e[2] >= q) nh <- nh + 1
    }
    rows4[[length(rows4) + 1]] <- c(s, cell_ids[ce], fI(q), fI(length(base)), fI(cc["both_within"]),
      fI(cc["rescued"]), fI(cc["spoiled"]), fI(cc["both_off"]), fI(pl), fI(ph), fI(nl), fI(nh))
  }
}
mk("counts_class.csv", c("set", "cell", "line", "n", "both_within", "rescued", "spoiled", "both_off",
                         "p_low", "p_high", "n_low", "n_high"), rows4)

# 8.5 counts_b
rows5 <- list()
for (wn in c("main", "creek")) for (s in set_ids) for (ce in 1:6) {
  base <- sel(wn, ce, s, FALSE)
  na <- 0; g5 <- 0; g10 <- 0; g15 <- 0
  mx <- NA_real_; mxt <- ""
  for (rc in base) {
    if (rc$above) {
      na <- na + 1
      if (rc$excess >= 5.0) g5 <- g5 + 1
      if (rc$excess >= 10.0) g10 <- g10 + 1
      if (rc$excess >= 15.0) g15 <- g15 + 1
      if (is.na(mx) || rc$excess > mx) { mx <- rc$excess; mxt <- rc$tick }
    }
  }
  rows5[[length(rows5) + 1]] <- c(wn, s, cell_ids[ce], fI(length(base)), fI(na), fI(g5), fI(g10),
                                  fI(g15), fD(mx), mxt)
}
mk("counts_b.csv", c("window", "set", "cell", "n_set", "n_above", "n_ge5", "n_ge10", "n_ge15",
                     "max_excess", "max_excess_tick"), rows5)

# 8.6 counts_c
rows6 <- list()
for (wn in c("main", "creek")) for (s in set_ids) for (ce in 1:6) {
  base <- sel(wn, ce, s, FALSE)
  for (q in 1:8) for (ln in c(15.0, 10.0, 25.0)) {
    w <- 0; lo <- 0; hi <- 0
    for (rc in base) {
      e <- rc$e[q]
      if (e <= -ln) lo <- lo + 1 else if (e >= ln) hi <- hi + 1 else w <- w + 1
    }
    rows6[[length(rows6) + 1]] <- c(wn, s, cell_ids[ce], num_names[q], fI(ln), fI(length(base)),
                                    fI(w), fI(lo), fI(hi))
  }
}
mk("counts_c.csv", c("window", "set", "cell", "number", "line", "n", "within", "low", "high"), rows6)

# 8.7 labels
rows7 <- list()
for (s in c("not_seen", "all")) for (ce in 1:6) {
  v <- cnt_nearer(sel("main", ce, s, TRUE))
  n <- v[1]; A <- v[2]; B <- v[3]
  lab <- if (n < 5) "too few runs to say" else if (3 * A >= 2 * n) "the cap helped" else
    if (3 * B >= 2 * n) "the cap hurt" else "no clear difference"
  rows7[[length(rows7) + 1]] <- c(s, cell_ids[ce], fI(n), fI(A), fI(B), fI(v[4]), lab)
}
mk("labels.csv", c("set", "cell", "n", "A", "B", "tie", "label"), rows7)

# 8.8 left_out
wr <- vapply(left, function(x) if (x[1] == "main") 1 else 2, 0)
hh <- vapply(left, function(x) x[2], "")
tk <- vapply(left, function(x) x[3], "")
cr <- vapply(left, function(x) match(x[4], clock_names, nomatch = 0), 0)
if (length(left) > 0) {
  lo <- order(wr, hh, tk, cr, method = "radix")
  rows8 <- lapply(left[lo], function(x) x)
} else rows8 <- list()
mk("left_out.csv", c("window", "hour", "tick", "clock", "reason"), rows8)

# 8.9 checks
chk <- list()
addc <- function(check, item, a = "", b = "", diff = "", result = "")
  chk[[length(chk) + 1]] <<- c(check, item, a, b, diff, result)
eqres <- function(a, b) if (a == b) "equal" else "different"

addc("log_rows", "all", fI(NL), fI(86), "", eqres(NL, 86))
cnt_part <- function(p) sum(kept & part == p)
for (it in list(list("main", "main", 49), list("main_lead_in", "main_lead", 3),
                list("creek", "creek", 31), list("creek_lead_in", "creek_lead", 3))) {
  n <- cnt_part(it[[2]])
  addc("run_count", it[[1]], fI(n), fI(it[[3]]), "", eqres(n, it[[3]]))
}
pred <- which(lg$out == "predicted")
for (i in pred) {
  u <- as.numeric(lg$corr_unc[i]); cap <- as.numeric(lg$ceil_lim[i])
  a <- if (lg$ceil_bound[i] == "true") 1 else 0
  b <- if (u > cap) 1 else 0
  res <- if (a == b) "ok" else if (abs(rnd(10.0 * u) - rnd(10.0 * cap)) <= 1.0) "tie_reported" else "disagree"
  addc("cap_bound", lg$tick[i], fB(a), fB(b), fD(abs(u - cap)), res)
}
for (i in pred) {
  a <- as.numeric(lg$ceil_lim[i]); b <- 1.2 * as.numeric(lg$lf_q[i])
  d <- abs(a - b)
  addc("cap_vs_lf", lg$tick[i], fD(a), fD(b), fD(d), if (d <= 0.05) "ok" else "off")
}
for (i in pred) {
  if (lg$ceil_bound[i] == "true") {
    a <- as.numeric(lg$final_cfs[i]); b <- rnd(as.numeric(lg$ceil_lim[i]))
    d <- abs(a - b)
    addc("cap_final", lg$tick[i], fD(a), fD(b), fD(d), if (d <= 1.0) "ok" else "off")
  } else addc("cap_final", lg$tick[i], "", "", "", "not_capped")
}
xcheck <- function(name, vcol, tcol, S) {
  for (i in seq_len(NL)) {
    if (lg[[vcol]][i] == "" || lg[[tcol]][i] == "") {
      addc(name, lg$tick[i], "", "", "", "no_log_value"); next
    }
    a <- as.numeric(lg[[vcol]][i])
    b <- Xexact(S, as.numeric(lg[[tcol]][i]))
    if (is.na(b)) addc(name, lg$tick[i], fD(a), "", "", "no_reading")
    else addc(name, lg$tick[i], fD(a), fD(b), fD(b - a), eqres(b, a))
  }
}
xcheck("lf_at_qT", "lf_q", "lf_qT", LF)
xcheck("ef_at_hT", "ef_h", "ef_hT", EF)
for (i in seq_len(NL)) {
  eh <- lg$ef_h[i]
  if (eh != "" && as.numeric(eh) >= 2.5 && as.numeric(eh) <= 20.0) {
    tc <- lg$in_tC[i]
    ex <- if (tc == "") "default-no-temp" else if (as.numeric(tc) <= 10.0) "cold" else "default"
    addc("ef_type", lg$tick[i], lg$ef_type[i], ex, "", if (lg$ef_type[i] == ex) "equal" else "different")
  } else addc("ef_type", lg$tick[i], "", "", "", "not_checked")
}
wr28 <- list(list("2026-11-28T23:10", 13400), list("2026-11-28T23:15", 13500),
             list("2026-11-28T23:50", 13900), list("2026-11-29T00:45", 14900),
             list("2026-11-29T01:50", 16500))
for (w in wr28) {
  x <- epoch_ms(paste0(w[[1]], ":00.000Z"))
  b <- Xexact(LF, x)
  if (is.na(b)) addc("written_28nov", w[[1]], fI(w[[2]]), "", "", "no_reading")
  else addc("written_28nov", w[[1]], fI(w[[2]]), fD(b), fD(b - w[[2]]), eqres(b, w[[2]]))
}
inr <- LF$r >= FALL_START_MS & LF$r <= FALL_END_MS
if (any(inr)) {
  rr <- LF$r[inr]; vv <- LF$v[inr]
  mxv <- max(vv)
  rm <- rr[vv == mxv]
  addc("falling_side", "max_value", fD(mxv))
  addc("falling_side", "max_count", fI(length(rm)))
  addc("falling_side", "max_first_ms", fI(min(rm)), iso_of(min(rm)))
  addc("falling_side", "max_last_ms", fI(max(rm)), iso_of(max(rm)))
  addc("falling_side", "not_covered", fB(if (max(rm) >= FALL_CUT_MS) 1 else 0))
} else {
  addc("falling_side", "max_value")
  addc("falling_side", "max_count", fI(0))
  addc("falling_side", "max_first_ms")
  addc("falling_side", "max_last_ms")
  addc("falling_side", "not_covered")
}
mk("checks.csv", c("check", "item", "a", "b", "diff", "result"), chk)
