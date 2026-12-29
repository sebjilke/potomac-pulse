suppressMessages(library(jsonlite))
options(digits = 10, scipen = 999)
BASE <- "/Users/sebjilke/Desktop/PotomacPulse/analysis/d26_forecast_comparison_2026-12-29"
DD <- file.path(BASE, "data"); OUT <- file.path(BASE, "r")
HMS <- 3.6e6
NOTES <- character(0)
note <- function(...) NOTES <<- c(NOTES, paste0(...))

## ---------- helpers ----------
iso_ms <- function(s) {
  base <- as.numeric(as.POSIXct(substr(s, 1, 19), tz = "UTC", format = "%Y-%m-%dT%H:%M:%S")) * 1000
  fr <- ifelse(grepl("\\.[0-9]+", s), sub("^[^.]*\\.([0-9]+).*$", "0.\\1", s), "0")
  base + round(as.numeric(fr) * 1000, 6)
}
readl <- function(f) lapply(readLines(file.path(DD, f), warn = FALSE), function(l) fromJSON(l, simplifyVector = FALSE))
nz <- function(x) if (is.null(x)) NA_real_ else as.numeric(x)
mkseries <- function(f) {
  d <- fromJSON(file.path(DD, f), simplifyVector = FALSE)
  r <- d$rows
  tm <- iso_ms(vapply(r, function(z) z[[1]], ""))
  v <- as.numeric(vapply(r, function(z) if (is.null(z[[2]])) NA_character_ else as.character(z[[2]]), ""))
  o <- order(tm)
  list(t = tm[o], v = v[o])
}
reading <- function(S, x) {
  out <- rep(NA_real_, length(x))
  ok <- !is.na(x)
  i <- findInterval(x[ok], S$t)
  val <- rep(NA_real_, length(i))
  g <- i >= 1
  val[g] <- ifelse((x[ok][g] - S$t[i[g]]) <= 30 * 60000, S$v[i[g]], NA_real_)
  out[ok] <- val
  out
}
mult <- function(q) 4139 * pmax(q, 1000)^(-0.5963) / 25.8
interp1 <- function(ha, cfs, H) {
  n <- length(ha)
  if (n == 0 || is.na(H)) return(NA_real_)
  bi <- which(ha <= H); ai <- which(ha >= H)
  b <- if (length(bi)) max(bi) else NA_integer_
  a <- if (length(ai)) min(ai) else NA_integer_
  if (!is.na(b) && !is.na(a) && b != a) {
    if (ha[a] == ha[b]) return(cfs[a])
    return(cfs[b] + (cfs[a] - cfs[b]) * (H - ha[b]) / (ha[a] - ha[b]))
  }
  if (!is.na(a)) return(cfs[a])
  if (!is.na(b)) return(cfs[b])
  NA_real_
}
off_of <- function(ha, cfs, lfq) {
  off0 <- interp1(ha, cfs, 0)
  if (is.na(off0) || off0 == 0) off0 <- cfs[1]
  if (!is.na(off0) && off0 != 0 && lfq != 0) lfq - off0 else 0
}
f0_at <- function(ha, cfs, offset, H) { r <- interp1(ha, cfs, H); if (is.na(r)) NA_real_ else max(0, r + offset) }

## ---------- load ----------
lf <- mkseries("lf.json"); por <- mkseries("por.json")
fc <- readl("nws_fc.jsonl"); ft_l <- readl("nws_fc_times.jsonl"); tk_l <- readl("tick_log.jsonl")
note("Loaded nws_fc ", length(fc), " rows, nws_fc_times ", length(ft_l), ", tick_log ", length(tk_l), ".")
ftt <- setNames(vapply(ft_l, function(z) nz(z$ft), 0), vapply(ft_l, function(z) z$t, ""))
tkt <- vapply(tk_l, function(z) z$t, "")
note("tick_log duplicate t: ", sum(duplicated(tkt)), "; nws_fc_times duplicate t: ", sum(duplicated(names(ftt))), ".")
tk_idx <- match(vapply(fc, function(z) z$t, ""), tkt)

## ---------- rises (done first) ----------
hours <- seq(iso_ms("2026-11-21T00:00:00Z"), iso_ms("2026-12-29T13:00:00Z"), by = HMS)
Hh <- reading(lf, hours); nH <- length(hours)
spans <- list(c("2026-11-25T00:00:00Z","2026-11-27T00:00:00Z","2026-12-01T00:00:00Z"),
              c("2026-12-06T00:00:00Z","2026-12-08T12:00:00Z","2026-12-12T00:00:00Z"),
              c("2026-12-13T00:00:00Z","2026-12-15T12:00:00Z","2026-12-19T12:00:00Z"),
              c("2026-12-23T00:00:00Z","2026-12-25T06:00:00Z","2026-12-27T06:00:00Z"))
rises <- list()
for (sp in spans) {
  s0 <- iso_ms(sp[1]); s1 <- iso_ms(sp[2]); pe <- iso_ms(sp[3])
  ii <- which(hours >= s0 & hours <= s1 & !is.na(Hh)); a <- ii[which.min(Hh[ii])]
  jj <- which(hours >= hours[a] & hours <= pe & !is.na(Hh)); pk <- jj[which.max(Hh[jj])]
  rises[[length(rises) + 1]] <- c(a = a, p = pk)
}
fmt <- function(ms) format(as.POSIXct(ms / 1000, origin = "1970-01-01", tz = "UTC"), "%Y-%m-%dT%H:%M:%SZ")
rdf <- data.frame(k = seq_along(rises),
                  a = vapply(rises, function(r) fmt(hours[r["a"]]), ""),
                  H_a = vapply(rises, function(r) Hh[r["a"]], 0),
                  p = vapply(rises, function(r) fmt(hours[r["p"]]), ""),
                  H_p = vapply(rises, function(r) Hh[r["p"]], 0), stringsAsFactors = FALSE)
write.csv(rdf, file.path(OUT, "rises.csv"), row.names = FALSE, quote = FALSE)
WIN_LO <- iso_ms("2026-11-25T00:00:00Z"); WIN_HI <- iso_ms("2026-12-27T06:00:59Z")
a_ms <- vapply(rises, function(r) hours[r["a"]], 0); p_ms <- vapply(rises, function(r) hours[r["p"]], 0)
inwin <- a_ms >= WIN_LO & a_ms <= WIN_HI
note("Rises found by the rule: ", nrow(rdf), "; starting inside the scored window: ", sum(inwin), ".")
rise_lo <- a_ms - 24 * HMS; rise_hi <- p_ms

## ---------- issue rows ----------
tt <- vapply(fc, function(z) z$t, "")
cand <- which(tt >= "2026-11-25T00:00:00Z" & tt <= "2026-12-27T06:00:59Z")
note("Candidate rows (t window): ", length(cand), ". Overall rows: ", length(fc), ".")
tickget <- function(ti, k) if (is.na(ti)) NA_real_ else nz(tk_l[[ti]][[k]])
build_row <- function(i) {
  z <- fc[[i]]; ti <- tk_idx[i]
  pts <- z$pts
  if (length(pts)) {
    m <- do.call(rbind, lapply(pts, function(p) vapply(p, function(v) if (is.null(v)) NA_real_ else as.numeric(v), 0)))
    o <- order(m[, 1]); m <- m[o, , drop = FALSE]
  } else m <- NULL
  list(i = i, t = z$t, ft = unname(ftt[z$t]), iss = nz(z$iss), why = z$why, npts = length(pts), vt = if (!is.null(m)) m[, 1] else numeric(0),
       flow = if (!is.null(m)) m[, 3] * 1000 else numeric(0), lfq = nz(z$lfq), fin = nz(z$fin), lfT = nz(z$lfT), porq = nz(z$porq), porT = nz(z$porT),
       out = if (is.null(z$out)) NA_character_ else z$out, has_tick = !is.na(ti),
       gf2lf = tickget(ti, "gf2lf"), histts = tickget(ti, "histts"), porqT = tickget(ti, "porqT"), lfqT = tickget(ti, "lfqT"),
       nohist = if (is.na(ti)) NA else isTRUE(tk_l[[ti]]$nohist), rst = if (is.na(ti) || is.null(tk_l[[ti]]$rst)) NA_character_ else tk_l[[ti]]$rst,
       tk_lfq = tickget(ti, "lfq"), tk_porq = tickget(ti, "porq"))
}
allrows <- lapply(seq_along(fc), build_row)
usable_flag <- function(r) { if (!is.null(r$why)) "why_not_null" else if (r$npts == 0) "no_pts" else if (!r$has_tick) "no_tick" else if (is.na(r$lfq) || is.na(r$fin) || r$lfq <= 0 || r$fin <= 0) "no_lfq_or_fin" else "ok" }
CNT <- list(); addc <- function(g, reason, n) CNT[[length(CNT) + 1]] <<- data.frame(group = g, reason = reason, n = n, stringsAsFactors = FALSE)
status <- vapply(allrows[cand], usable_flag, "")
addc("rows", "candidate", length(cand))
for (s in c("why_not_null", "no_pts", "no_tick", "no_lfq_or_fin")) addc("drop", s, sum(status == s))
addc("rows", "usable", sum(status == "ok"))
outs <- table(vapply(allrows[cand], function(r) ifelse(is.na(r$out), "NA", r$out), ""))
for (nm in names(outs)) addc("out_value(candidates)", nm, as.integer(outs[[nm]]))
outs2 <- table(vapply(allrows[cand][status == "ok"], function(r) ifelse(is.na(r$out), "NA", r$out), ""))
for (nm in names(outs2)) addc("out_value(usable)", nm, as.integer(outs2[[nm]]))
U <- allrows[cand][status == "ok"]
U <- U[order(vapply(U, function(r) r$t, ""))]
nU <- length(U)
note("Usable rows: ", nU, ". Point of Rocks failures not identifiable (series not exported); the usable filter is all there is.")

## ---------- checks ----------
chk <- list()
for (r in U) {
  a <- reading(lf, r$lfT); b <- r$lfq
  chk[[length(chk) + 1]] <- data.frame(check = "in.lfq_vs_reading(lf,lfT)", t = r$t, a_input = b, b_usgs = a, pct = ifelse(is.na(a), NA, 100 * (b - a) / a), stringsAsFactors = FALSE)
  pa <- reading(por, r$porqT); pb <- r$tk_porq
  chk[[length(chk) + 1]] <- data.frame(check = "tick.porq_vs_reading(por,porqT)", t = r$t, a_input = pb, b_usgs = pa, pct = ifelse(is.na(pa), NA, 100 * (pb - pa) / pa), stringsAsFactors = FALSE)
  chk[[length(chk) + 1]] <- data.frame(check = "nws.porq_vs_reading(por,porT)", t = r$t, a_input = r$porq, b_usgs = reading(por, r$porT), pct = NA_real_, stringsAsFactors = FALSE)
  chk[[length(chk)]]$pct <- ifelse(is.na(chk[[length(chk)]]$b_usgs), NA, 100 * (chk[[length(chk)]]$a_input - chk[[length(chk)]]$b_usgs) / chk[[length(chk)]]$b_usgs)
  chk[[length(chk) + 1]] <- data.frame(check = "tick.lfq_vs_nws.lfq", t = r$t, a_input = r$tk_lfq, b_usgs = r$lfq, pct = ifelse(r$lfq == 0, NA, 100 * (r$tk_lfq - r$lfq) / r$lfq), stringsAsFactors = FALSE)
}
chk <- do.call(rbind, chk); chk$over2pct <- !is.na(chk$pct) & abs(chk$pct) > 2
chk$pct <- round(chk$pct, 6)
write.csv(chk, file.path(OUT, "checks.csv"), row.names = FALSE, quote = FALSE)
for (cn in unique(chk$check)) {
  s <- chk[chk$check == cn, ]
  addc("check", paste0(cn, ":n_missing_reading"), sum(is.na(s$pct)))
  addc("check", paste0(cn, ":n_over_2pct"), sum(s$over2pct))
  addc("check", paste0(cn, ":n_nonzero_diff"), sum(!is.na(s$pct) & s$pct != 0))
}

## ---------- build per (row, h) table ----------
HS <- c(6, 12, 24, 48)
Tf <- vapply(U, function(r) 6.5 * mult(r$fin), 0)
rows_out <- list(); f0csv <- list()
prev <- NULL
allF <- logical(nU); age <- numeric(nU)
for (k in seq_len(nU)) {
  r <- U[[k]]; now <- r$ft
  ha <- (r$vt - now) / HMS; cfs <- r$flow
  allFuture <- r$vt[1] > now; allF[k] <- allFuture
  age[k] <- (now - r$iss) / HMS
  off <- off_of(ha, cfs, r$lfq)
  off_p0 <- if (allFuture) 0 else off
  off_p <- if (allFuture) {
    if (!is.null(prev)) {
      hap <- (prev$vt - now) / HMS; i0 <- interp1(hap, prev$flow, 0)
      if (!is.na(i0) && prev$vt[1] <= now) r$lfq - i0 else 0
    } else 0
  } else off
  TGL <- r$gf2lf
  backed48 <- (r$vt[length(r$vt)] >= now + (48 + Tf[k]) * HMS)
  for (h in HS) {
    F0 <- f0_at(ha, cfs, off, h + Tf[k])
    F0p0 <- f0_at(ha, cfs, off_p0, h + Tf[k])
    F0p <- f0_at(ha, cfs, off_p, h + Tf[k])
    F0t <- if (is.na(TGL)) NA_real_ else f0_at(ha, cfs, off, h + TGL)
    # R
    hist <- r$histts; porT <- r$porqT
    Rv <- NA_real_; inside <- NA
    if (!is.na(hist) && !is.na(porT)) inside <- (hist + h * HMS <= porT)
    if (!isTRUE(r$nohist) && !is.na(hist) && !is.na(porT) && !is.na(TGL) && !is.na(r$lfqT)) {
      uS <- min(hist + h * HMS, porT); uL <- hist - TGL * HMS - (now - r$lfqT)
      qa <- reading(por, uS); qb <- reading(por, uL)
      if (!is.na(qa) && !is.na(qb)) Rv <- r$lfq + qa - qb
    }
    s <- now + h * HMS
    Y1 <- if (is.na(TGL)) NA_real_ else reading(lf, s + TGL * HMS)
    Y2 <- reading(lf, s + Tf[k] * HMS)
    Y3 <- reading(lf, s)
    # last backed 6h step within-row (for held rows at 48)
    rows_out[[length(rows_out) + 1]] <- data.frame(k = k, h = h, ft = now, F0 = F0, F0p0 = F0p0, F0p = F0p, F0t = F0t, P = r$lfq, E = r$fin,
                                                    R = Rv, inside = inside, Y1 = Y1, Y2 = Y2, Y3 = Y3, stringsAsFactors = FALSE)
  }
  f0csv[[k]] <- c(rows_out[[length(rows_out) - 3]]$F0, rows_out[[length(rows_out) - 2]]$F0, rows_out[[length(rows_out) - 1]]$F0, rows_out[[length(rows_out)]]$F0)
  prev <- r
}
W <- do.call(rbind, rows_out)
f0m <- do.call(rbind, f0csv)
write.csv(data.frame(t = vapply(U, function(r) r$t, ""), ft = sprintf("%.0f", vapply(U, function(r) r$ft, 0)),
                     F0_6 = sprintf("%.6f", f0m[, 1]), F0_12 = sprintf("%.6f", f0m[, 2]), F0_24 = sprintf("%.6f", f0m[, 3]), F0_48 = sprintf("%.6f", f0m[, 4])),
          file.path(OUT, "f0_rows.csv"), row.names = FALSE, quote = FALSE)

# row-level attributes
ftU <- vapply(U, function(r) r$ft, 0)
dayU <- format(as.POSIXct(ftU / 1000, origin = "1970-01-01", tz = "UTC"), "%Y-%m-%d")
rstU <- vapply(U, function(r) r$rst, ""); lfqU <- vapply(U, function(r) r$lfq, 0)
backedU <- vapply(seq_len(nU), function(k) { r <- U[[k]]; r$vt[length(r$vt)] >= r$ft + (48 + Tf[k]) * HMS }, TRUE)
ageband <- cut(age, c(-Inf, 12, 24, 36, 48, Inf), right = FALSE, labels = c("age0_12", "age12_24", "age24_36", "age36_48", "age48p"))
ageband[age < 0] <- "age0_12"
riseK <- sapply(seq_along(rises), function(j) ftU >= rise_lo[j] & ftU <= rise_hi[j])
riseAny <- rowSums(riseK) > 0
W$day <- dayU[W$k]; W$rst <- rstU[W$k]; W$lfq <- lfqU[W$k]; W$allF <- allF[W$k]; W$backed <- backedU[W$k]; W$age <- ageband[W$k]
for (j in 1:4) W[[paste0("rise", j)]] <- riseK[W$k, j]
W$rise <- riseAny[W$k]
for (h in HS) addc("rows_per_h", paste0("h", h, ":rise_rows"), sum(W$h == h & W$rise))
addc("rows", "A3p_rows(allFuture)", sum(allF)); addc("rows", "age_negative", sum(age < 0))
for (b in levels(ageband)) addc("age_band_rows", b, sum(ageband == b))

## truth/scoring validity
tr_names <- c("Y1", "Y2", "Y3")
for (tn in tr_names) for (h in HS) {
  s <- W[W$h == h, ]
  y <- s[[tn]]
  armmiss <- is.na(s$F0) | is.na(s$F0p0) | is.na(s$F0p) | is.na(s$F0t) | is.na(s$P) | is.na(s$E)
  addc(paste0("score_", tn, "_h", h), "usable_rows", nrow(s))
  addc(paste0("score_", tn, "_h", h), "truth_missing", sum(is.na(y)))
  addc(paste0("score_", tn, "_h", h), "truth_below_500", sum(!is.na(y) & y < 500))
  addc(paste0("score_", tn, "_h", h), "arm_missing(F0t NA from gf2lf)", sum(armmiss))
  addc(paste0("score_", tn, "_h", h), "main_set_n", sum(!armmiss & !is.na(y) & y >= 500))
  main <- !armmiss & !is.na(y) & y >= 500
  addc(paste0("score_", tn, "_h", h), "R_missing_in_main", sum(main & is.na(s$R)))
  addc(paste0("score_", tn, "_h", h), "R_present_not_inside", sum(main & !is.na(s$R) & !isTRUE(NA) & !(s$inside %in% TRUE)))
  addc(paste0("score_", tn, "_h", h), "R_set_n", sum(main & !is.na(s$R) & (s$inside %in% TRUE)))
  addc(paste0("score_", tn, "_h", h), "R_all_hours_n", sum(main & !is.na(s$R)))
}

## ---------- bootstrap matrices ----------
days <- sort(unique(dayU)); alldays <- format(seq(as.Date("2026-11-25"), as.Date("2026-12-27"), by = "day"))
stopifnot(all(days %in% alldays))
mkM <- function(f) {
  b <- read.csv(file.path(DD, f), stringsAsFactors = FALSE)
  di <- match(b$day, alldays); stopifnot(!any(is.na(di)))
  nr <- max(b$resample)
  M <- matrix(tabulate((b$resample - 1) * length(alldays) + di, nbins = nr * length(alldays)), nrow = nr, byrow = TRUE)
  M
}
MB <- list(b3 = mkM("boot_idx_b3.csv"), b5 = mkM("boot_idx_b5.csv"))
note("Bootstrap matrices: b3 ", paste(dim(MB$b3), collapse = "x"), ", b5 ", paste(dim(MB$b5), collapse = "x"), ", days ", length(alldays), ".")
dI <- function(day) match(day, alldays)
dsum <- function(x, di, nd) { o <- numeric(nd); tp <- rowsum(x, di); o[as.integer(rownames(tp))] <- tp[, 1]; o }
bootD <- function(day, aX, aRef, M) {
  di <- dI(day); nd <- length(alldays)
  n <- tabulate(di, nd)
  sx <- dsum(aX, di, nd); sr <- dsum(aRef, di, nd)
  nr <- as.numeric(M %*% n)
  ok <- nr > 0
  Dr <- (as.numeric(M %*% sx) - as.numeric(M %*% sr))[ok] / nr[ok]
  q <- if (length(Dr)) quantile(Dr, c(0.025, 0.975), type = 7, names = FALSE) else c(NA, NA)
  c(lo = q[1], hi = q[2], skips = sum(!ok))
}
bootD2 <- function(dayX, aX, dayR, aR, M) { # different pair sets: mean(aX) - mean(aR) per resample
  nd <- length(alldays)
  g <- function(day, a) { di <- dI(day); list(n = tabulate(di, nd), s = dsum(a, di, nd)) }
  x <- g(dayX, aX); r <- g(dayR, aR)
  nx <- as.numeric(M %*% x$n); nr <- as.numeric(M %*% r$n)
  ok <- nx > 0 & nr > 0
  Dr <- (as.numeric(M %*% x$s)[ok] / nx[ok]) - (as.numeric(M %*% r$s)[ok] / nr[ok])
  q <- if (length(Dr)) quantile(Dr, c(0.025, 0.975), type = 7, names = FALSE) else c(NA, NA)
  c(lo = q[1], hi = q[2], skips = sum(!ok))
}

## ---------- subsets ----------
sub_names <- function(h) {
  s <- c("all", "trend_rising", "trend_steady", "trend_falling", "flow_lt6k", "flow_6to25k", "flow_ge25k", "a3p", "not_a3p", "rise", paste0("rise_", 1:4),
         paste0("no_rise_", 1:4), paste0("a3p_no_rise_", 1:4))
  if (h == 48) s <- c(s, "backed", "held", paste0("backed_", levels(ageband)), paste0("held_", levels(ageband)))
  s
}
sub_mask <- function(s, d) {
  switch(s, all = rep(TRUE, nrow(d)), trend_rising = d$rst == "rising", trend_steady = d$rst == "steady", trend_falling = d$rst == "falling",
         flow_lt6k = d$lfq < 6000, flow_6to25k = d$lfq >= 6000 & d$lfq < 25000, flow_ge25k = d$lfq >= 25000,
         a3p = d$allF, not_a3p = !d$allF, rise = d$rise, rise_1 = d$rise1, rise_2 = d$rise2, rise_3 = d$rise3, rise_4 = d$rise4,
         no_rise_1 = !d$rise1, no_rise_2 = !d$rise2, no_rise_3 = !d$rise3, no_rise_4 = !d$rise4,
         a3p_no_rise_1 = d$allF & !d$rise1, a3p_no_rise_2 = d$allF & !d$rise2, a3p_no_rise_3 = d$allF & !d$rise3, a3p_no_rise_4 = d$allF & !d$rise4,
         backed = d$backed, held = !d$backed,
         { if (grepl("^backed_", s)) d$backed & d$age == sub("^backed_", "", s) else if (grepl("^held_", s)) (!d$backed) & d$age == sub("^held_", "", s) else stop(s) })
}
mets <- function(e) {
  a <- abs(e)
  c(mae = mean(a), medae = median(a), mse = mean(e), p25 = 100 * mean(a > 25), n = length(e))
}

res <- list(); rn <- 0
addr <- function(kind, truth, h, subset, arm, ref, block, n, value, lo = NA, hi = NA, skips = NA) {
  rn <<- rn + 1
  res[[rn]] <<- list(kind, truth, h, subset, arm, ref, block, n, value, lo, hi, skips)
}
xarms <- c("P", "E", "F0p0", "F0p", "F0t")
armlab <- c(F0 = "F0", F0p0 = "F0-p0", F0p = "F0-p", F0t = "F0-t", P = "P", E = "E", R = "R")
D_store <- new.env()
for (tn in tr_names) for (h in HS) {
  d <- W[W$h == h, ]
  y <- d[[tn]]
  armmiss <- is.na(d$F0) | is.na(d$F0p0) | is.na(d$F0p) | is.na(d$F0t) | is.na(d$P) | is.na(d$E)
  main <- !armmiss & !is.na(y) & y >= 500
  d$y <- y
  for (a in c("F0", "F0p0", "F0p", "F0t", "P", "E", "R")) d[[paste0("e_", a)]] <- 100 * (d[[a]] - y) / y
  Rpres <- main & !is.na(d$R)
  Rset <- Rpres & (d$inside %in% TRUE)
  for (s in sub_names(h)) {
    sm <- sub_mask(s, d)
    sets <- list(main = main & sm, Rset = Rset & sm, Rall = Rpres & sm)
    for (bk in names(sets)) {
      idx <- sets[[bk]]
      if (!any(idx)) {
        arms <- if (bk == "main") c("F0", "F0p0", "F0p", "F0t", "P", "E") else if (bk == "Rset") c("F0", "F0p0", "F0p", "F0t", "P", "E", "R") else c("F0", "R")
        for (a in arms) { addr("metric:n", tn, h, s, armlab[[a]], "", bk, 0, 0) }
        next
      }
      arms <- if (bk == "main") c("F0", "F0p0", "F0p", "F0t", "P", "E") else if (bk == "Rset") c("F0", "F0p0", "F0p", "F0t", "P", "E", "R") else c("F0", "R")
      for (a in arms) {
        m <- mets(d[[paste0("e_", a)]][idx])
        nm <- armlab[[a]]
        addr("metric:mae", tn, h, s, nm, "", bk, m[["n"]], m[["mae"]]); addr("metric:medae", tn, h, s, nm, "", bk, m[["n"]], m[["medae"]])
        addr("metric:mse", tn, h, s, nm, "", bk, m[["n"]], m[["mse"]]); addr("metric:p25", tn, h, s, nm, "", bk, m[["n"]], m[["p25"]])
        addr("metric:n", tn, h, s, nm, "", bk, m[["n"]], m[["n"]])
      }
    }
    # diffs
    blocks <- if (grepl("no_rise", s)) "b3" else c("b3", "b5")
    do_diff <- function(armX, idx, label) {
      if (!any(idx)) { for (b in blocks) addr("diff", tn, h, s, label, "F0", b, 0, NA, NA, NA, NA); return(invisible()) }
      aX <- abs(d[[paste0("e_", armX)]][idx]); aF <- abs(d$e_F0[idx]); dy <- d$day[idx]
      val <- mean(aX) - mean(aF)
      for (b in blocks) { bb <- bootD(dy, aX, aF, MB[[b]]); addr("diff", tn, h, s, label, "F0", b, sum(idx), val, bb[["lo"]], bb[["hi"]], bb[["skips"]]) }
    }
    for (x in xarms) do_diff(x, main & sm, armlab[[x]])
    do_diff("R", Rset & sm, "R")
    do_diff("R", Rpres & sm, "R_allhours")
  }
  # Rule 4: held minus backed (h = 48), F0 abs error
  if (h == 48) {
    for (band in c("all", levels(ageband))) {
      bm <- if (band == "all") rep(TRUE, nrow(d)) else d$age == band
      ib <- main & bm & d$backed; ih <- main & bm & !d$backed
      sname <- if (band == "all") "all" else band
      if (any(ib) && any(ih)) {
        aH <- abs(d$e_F0[ih]); aB <- abs(d$e_F0[ib]); val <- mean(aH) - mean(aB)
        for (b in c("b3", "b5")) { bb <- bootD2(d$day[ih], aH, d$day[ib], aB, MB[[b]]); addr("diff", tn, h, sname, "F0_held", "F0_backed", b, sum(ih) + sum(ib), val, bb[["lo"]], bb[["hi"]], bb[["skips"]]) }
      } else for (b in c("b3", "b5")) addr("diff", tn, h, sname, "F0_held", "F0_backed", b, sum(ih) + sum(ib), NA, NA, NA, NA)
    }
    # within-row: held rows, error at 48 vs error at furthest backed 6h step
    kk <- d$k
    step_abs <- rep(NA_real_, nrow(d))
    for (ii in which(main & !d$backed)) {
      r <- U[[kk[ii]]]; now <- r$ft; ha <- (r$vt - now) / HMS; cfs <- r$flow
      lastha <- ha[length(ha)]
      hp <- floor((lastha - Tf[kk[ii]]) / 6) * 6
      if (hp < 6) next
      off <- off_of(ha, cfs, r$lfq)
      fh <- f0_at(ha, cfs, off, hp + Tf[kk[ii]])
      s2 <- now + hp * HMS
      yy <- switch(tn, Y1 = if (is.na(r$gf2lf)) NA_real_ else reading(lf, s2 + r$gf2lf * HMS), Y2 = reading(lf, s2 + Tf[kk[ii]] * HMS), Y3 = reading(lf, s2))
      if (!is.na(fh) && !is.na(yy) && yy >= 500) step_abs[ii] <- abs(100 * (fh - yy) / yy)
    }
    ok <- main & !d$backed & !is.na(step_abs)
    if (any(ok)) {
      a48 <- abs(d$e_F0[ok]); ast <- step_abs[ok]; val <- mean(a48) - mean(ast)
      addr("metric:mae", tn, h, "held_within", "F0_48", "", "within", sum(ok), mean(a48)); addr("metric:mae", tn, h, "held_within", "F0_laststep", "", "within", sum(ok), mean(ast))
      for (b in c("b3", "b5")) { bb <- bootD(d$day[ok], a48, ast, MB[[b]]); addr("diff", tn, h, "held_within", "F0_48", "F0_laststep", b, sum(ok), val, bb[["lo"]], bb[["hi"]], bb[["skips"]]) }
    } else addr("metric:n", tn, h, "held_within", "F0_48", "", "within", 0, 0)
  }
}
R <- do.call(rbind, lapply(res, function(z) data.frame(kind = z[[1]], truth = z[[2]], h = z[[3]], subset = z[[4]], arm = z[[5]], ref = z[[6]], block = z[[7]],
                                                      n = z[[8]], value = z[[9]], lo = z[[10]], hi = z[[11]], skips = z[[12]], stringsAsFactors = FALSE)))
R <- R[order(R$kind, R$truth, R$h, R$subset, R$arm, R$ref, R$block, method = "radix"), ]
Rw <- R
for (cn in c("value", "lo", "hi")) Rw[[cn]] <- ifelse(is.na(Rw[[cn]]), "", sprintf("%.6f", Rw[[cn]]))
Rw$skips <- ifelse(is.na(Rw$skips), "", as.character(Rw$skips))
write.csv(Rw, file.path(OUT, "results_R.csv"), row.names = FALSE, quote = FALSE)

## ---------- verdicts ----------
key <- function(kind, truth, h, subset, arm, block) paste(kind, truth, h, subset, arm, block, sep = "|")
Rk <- setNames(seq_len(nrow(R)), key(R$kind, R$truth, R$h, R$subset, R$arm, R$block))
getD <- function(truth, h, subset, arm, block) { i <- Rk[key("diff", truth, h, subset, arm, block)]; if (is.na(i)) c(value = NA, lo = NA, hi = NA, n = NA) else c(value = R$value[i], lo = R$lo[i], hi = R$hi[i], n = R$n[i]) }
getM <- function(truth, h, subset, arm, metric, block = "main") { i <- Rk[key(paste0("metric:", metric), truth, h, subset, arm, block)]; if (is.na(i)) NA_real_ else R$value[i] }
le <- function(a, b) !is.na(a) && !is.na(b) && a <= b
ge <- function(a, b) !is.na(a) && !is.na(b) && a >= b
robust_blocks <- function(truth, h, subset_all, arm, cond) {
  ok5 <- cond(getD(truth, h, subset_all, arm, "b5"))
  okr <- all(vapply(1:4, function(j) cond(getD(truth, h, paste0(if (subset_all == "all") "" else paste0(subset_all, "_"), "no_rise_", j), arm, "b3")), TRUE))
  ok5 && okr
}
verd <- list()
addv <- function(rule, x, h, v, num, v2 = "", v3 = "", flips = "") verd[[length(verd) + 1]] <<- data.frame(rule = rule, x = x, h = h, verdict = v, numbers = num, verdict_Y2 = v2, verdict_Y3 = v3, flips = flips, stringsAsFactors = FALSE)
f3 <- function(v) ifelse(is.na(v), "NA", sprintf("%.3f", v))
rule1 <- function(tn, X, h) {
  lab <- armlab[[X]]
  dd <- getD(tn, h, "all", lab, "b3")
  c1 <- le(dd[["hi"]], -1.0)
  mX <- getM(tn, h, "trend_rising", lab, "mae"); mF <- getM(tn, h, "trend_rising", "F0", "mae")
  sX <- getM(tn, h, "trend_rising", lab, "mse"); sF <- getM(tn, h, "trend_rising", "F0", "mse")
  c2 <- le(mX - mF, 0.5); c3 <- ge(sX, sF)
  rb <- robust_blocks(tn, h, "all", lab, function(z) le(z[["hi"]], -1.0))
  v <- if (c1 && c2 && c3 && rb) "PROPOSE" else "KEEP"
  list(v = v, num = sprintf("D=%s [%s, %s] n=%s; rising dMAE=%s mse_X=%s mse_F0=%s; conds c1=%s c2=%s c3=%s robust=%s", f3(dd[["value"]]), f3(dd[["lo"]]), f3(dd[["hi"]]), dd[["n"]], f3(mX - mF), f3(sX), f3(sF), c1, c2, c3, rb))
}
for (X in c("P", "E")) for (h in c(6, 12, 24)) {
  a <- rule1("Y1", X, h); b <- rule1("Y2", X, h); c <- rule1("Y3", X, h)
  addv("1", X, h, a$v, a$num, b$v, c$v, ifelse(b$v != a$v || c$v != a$v, "yes", "no"))
}
rule2 <- function(tn) {
  nums <- character(0); sub <- "a3p"; arm <- "F0-p0"
  dd <- lapply(HS, function(h) getD(tn, h, sub, arm, "b3")); names(dd) <- HS
  prop_cond <- function(getter) {
    (le(getter(6)[["hi"]], -1.0) || le(getter(12)[["hi"]], -1.0)) && all(vapply(HS, function(h) le(getter(h)[["hi"]], 0.5), TRUE))
  }
  c0 <- prop_cond(function(h) getD(tn, h, sub, arm, "b3"))
  c5 <- prop_cond(function(h) getD(tn, h, sub, arm, "b5"))
  cr <- all(vapply(1:4, function(j) prop_cond(function(h) getD(tn, h, paste0("a3p_no_rise_", j), arm, "b3")), TRUE))
  rb <- c5 && cr
  close <- all(vapply(HS, function(h) { z <- getD(tn, h, sub, arm, "b3"); ge(z[["lo"]], -0.5) && le(z[["hi"]], 0.5) }, TRUE))
  v <- if (c0 && rb) "PROPOSE" else if (close) "CLOSE" else "UNCLEAR"
  num <- paste(vapply(HS, function(h) { z <- getD(tn, h, sub, arm, "b3"); sprintf("h%d D=%s [%s,%s] n=%s", h, f3(z[["value"]]), f3(z[["lo"]]), f3(z[["hi"]]), z[["n"]]) }, ""), collapse = "; ")
  list(v = v, num = paste0(num, sprintf("; base=%s b5=%s no_rise=%s close=%s", c0, c5, cr, close)))
}
r2 <- rule2("Y1"); r2b <- rule2("Y2"); r2c <- rule2("Y3")
addv("2", "F0-p0", "6,12,24,48", r2$v, r2$num, r2b$v, r2c$v, ifelse(r2b$v != r2$v || r2c$v != r2$v, "yes", "no"))
rule3 <- function(tns) {
  hi <- unlist(lapply(tns, function(tn) vapply(HS, function(h) getD(tn, h, "all", "F0-t", "b3")[["hi"]], 0)))
  nm <- unlist(lapply(tns, function(tn) paste0(tn, "_h", HS)))
  bad <- any(!is.na(hi) & hi > 0.5)
  list(v = if (bad) "NOT_RECOMMENDED" else "RECOMMEND", num = paste(sprintf("%s hi=%s", nm, f3(hi)), collapse = "; "))
}
r3 <- rule3(c("Y2", "Y3")); r3a <- rule3("Y2"); r3b <- rule3("Y3")
addv("3", "F0-t", "6,12,24,48", r3$v, r3$num, r3a$v, r3b$v, ifelse(r3a$v != r3$v || r3b$v != r3$v, "yes", "no"))
# rule 4: reported
for (band in c("all", levels(ageband))) {
  z <- getD("Y1", 48, band, "F0_held", "b3")
  mb <- getM("Y1", 48, if (band == "all") "backed" else paste0("backed_", band), "F0", "mae"); mh <- getM("Y1", 48, if (band == "all") "held" else paste0("held_", band), "F0", "mae")
  nb <- getM("Y1", 48, if (band == "all") "backed" else paste0("backed_", band), "F0", "n"); nh <- getM("Y1", 48, if (band == "all") "held" else paste0("held_", band), "F0", "n")
  addv("4", paste0("held-backed ", band), 48, "REPORTED", sprintf("MAE backed=%s (n=%s) held=%s (n=%s); D(held-backed)=%s [%s,%s]", f3(mb), nb, f3(mh), nh, f3(z[["value"]]), f3(z[["lo"]]), f3(z[["hi"]])))
}
z <- getD("Y1", 48, "held_within", "F0_48", "b3")
addv("4", "within-row held: err48 - err at furthest backed step", 48, "REPORTED", sprintf("n=%s D=%s [%s,%s]; MAE48=%s MAE_laststep=%s", z[["n"]], f3(z[["value"]]), f3(z[["lo"]]), f3(z[["hi"]]), f3(getM("Y1", 48, "held_within", "F0_48", "mae", "within")), f3(getM("Y1", 48, "held_within", "F0_laststep", "mae", "within"))))
rule5 <- function(tn) {
  get <- function(h, b, s = "all") getD(tn, h, s, "R", b)
  hs <- c(6, 12)
  cp <- function(g) le(g(6)[["hi"]], -1.0) || le(g(12)[["hi"]], -1.0)
  c0 <- cp(function(h) get(h, "b3")); c5 <- cp(function(h) get(h, "b5"))
  cr <- all(vapply(1:4, function(j) cp(function(h) get(h, "b3", paste0("no_rise_", j))), TRUE))
  rb <- c5 && cr
  eq <- all(vapply(hs, function(h) { z <- get(h, "b3"); (ge(z[["lo"]], -0.5) && le(z[["hi"]], 0.5)) || (!is.na(z[["lo"]]) && z[["lo"]] > 0) }, TRUE))
  v <- if (c0 && rb) "PROPOSE" else if (eq) "CLOSE" else "UNCLEAR"
  num <- paste(vapply(hs, function(h) { z <- get(h, "b3"); sprintf("h%d D=%s [%s,%s] n=%s", h, f3(z[["value"]]), f3(z[["lo"]]), f3(z[["hi"]]), z[["n"]]) }, ""), collapse = "; ")
  list(v = v, num = paste0(num, sprintf("; base=%s b5=%s no_rise=%s closecond=%s", c0, c5, cr, eq)))
}
r5 <- rule5("Y1"); r5b <- rule5("Y2"); r5c <- rule5("Y3")
addv("5", "R", "6,12", r5$v, r5$num, r5b$v, r5c$v, ifelse(r5b$v != r5$v || r5c$v != r5$v, "yes", "no"))
V <- do.call(rbind, verd)
write.csv(V, file.path(OUT, "verdicts.csv"), row.names = FALSE)

## ---------- fidelity ----------
pend <- readl("forecast_pending.jsonl")
fid <- list()
usable_all <- vapply(allrows, function(r) usable_flag(r) == "ok", TRUE)
ftall <- vapply(allrows, function(r) r$ft, 0); issall <- vapply(allrows, function(r) r$iss, 0)
for (z in pend) {
  d <- z$d; ca <- iso_ms(d$createdAt); hz <- nz(d$horizon)
  ok <- which(usable_all & !is.na(ftall) & ftall <= ca & ftall > ca - 70 * 60000)
  rec <- list(id = z$id, createdAt = d$createdAt, horizon = hz, predicted = nz(d$predictedCFS), rebuilt = NA_real_, pct = NA_real_, row_t = NA_character_, status = "no_row", iss_ok = NA)
  if (length(ok)) {
    sel <- ok[which.max(ftall[ok])]
    r <- allrows[[sel]]
    others <- which(usable_all & !is.na(ftall) & ftall <= ca)
    iss_ok <- !any(issall[others] > r$iss, na.rm = TRUE)
    rec$iss_ok <- iss_ok; rec$row_t <- r$t
    if (!iss_ok) rec$status <- "dropped_older_iss" else {
      Tfr <- 6.5 * mult(r$fin); ha <- (r$vt - ca) / HMS; cf <- r$flow; lq <- nz(d$persistenceCFS)
      off <- off_of(ha, cf, lq)
      rec$rebuilt <- f0_at(ha, cf, off, hz + Tfr)
      rec$pct <- 100 * (rec$rebuilt - rec$predicted) / rec$predicted; rec$status <- "ok"
    }
  }
  fid[[length(fid) + 1]] <- rec
}
Fd <- do.call(rbind, lapply(fid, function(z) data.frame(type = "row", id = z$id, createdAt = z$createdAt, horizon = z$horizon, predicted = z$predicted, rebuilt = z$rebuilt,
                                                          pct_diff = z$pct, nws_row_t = z$row_t, status = z$status, within_0.2pct = ifelse(is.na(z$pct), NA, abs(z$pct) <= 0.2), stringsAsFactors = FALSE)))
pl <- split(Fd, Fd$createdAt)
plr <- do.call(rbind, lapply(names(pl), function(ca) { s <- pl[[ca]]; data.frame(createdAt = ca, rows = nrow(s), all_rebuilt = all(s$status == "ok"), all_within = all(s$status == "ok") & all(s$within_0.2pct %in% TRUE), maxabs = suppressWarnings(max(abs(s$pct_diff), na.rm = TRUE))) }))
plr$maxabs[is.infinite(plr$maxabs)] <- NA
share_all <- mean(plr$all_within); share_reb <- mean(plr$all_within[plr$all_rebuilt])
summ <- data.frame(type = "summary", id = c("pending_rows", "page_loads", "page_loads_all_rebuilt", "page_loads_all_within_0.2pct", "share_within_over_all_page_loads", "share_within_over_rebuilt_page_loads", "rows_status_ok", "rows_dropped_older_iss", "rows_no_row", "max_abs_pct_rows"),
                   createdAt = "", horizon = NA, predicted = NA,
                   rebuilt = c(nrow(Fd), nrow(plr), sum(plr$all_rebuilt), sum(plr$all_within), share_all, share_reb, sum(Fd$status == "ok"), sum(Fd$status == "dropped_older_iss"), sum(Fd$status == "no_row"), max(abs(Fd$pct_diff), na.rm = TRUE)),
                   pct_diff = NA, nws_row_t = "", status = "", within_0.2pct = NA, stringsAsFactors = FALSE)
Fd$pct_diff <- round(Fd$pct_diff, 6); Fd$rebuilt <- round(Fd$rebuilt, 6)
FdOut <- rbind(Fd, summ)
write.csv(FdOut, file.path(OUT, "fidelity.csv"), row.names = FALSE, quote = FALSE, na = "")
pl2 <- plr; pl2$maxabs <- round(pl2$maxabs, 6)
write.table(cbind(type = "page_load", pl2), file.path(OUT, "fidelity.csv"), sep = ",", row.names = FALSE, col.names = FALSE, quote = FALSE, append = TRUE, na = "")

## ---------- counts ----------
Cn <- do.call(rbind, CNT)
write.csv(Cn, file.path(OUT, "counts.csv"), row.names = FALSE, quote = FALSE)

## ---------- notes ----------
note("Rises: ", paste(sprintf("k%d a=%s p=%s", rdf$k, rdf$a, rdf$p), collapse = "; "), ".")
note("Fidelity: ", nrow(Fd), " pending rows, ", nrow(plr), " page loads; share within 0.2% over all page loads = ", sprintf("%.4f", share_all), ", over rebuilt page loads = ", sprintf("%.4f", share_reb), ".")
note("AMBIGUITIES RESOLVED: (1) Rises: Amendment A1 implemented (fixed spans); the original section G rule was first run and found 45 degenerate rises (not used). (2) Robustness for Rule 1/5 re-evaluates only the interval condition (hi <= -1.0) under b5 and under each no_rise_k (b3); trend_rising point conditions are not recomputed per no_rise_k. (3) Rule 2 robustness under no_rise_k uses extra subsets a3p_no_rise_k (a3p intersect no_rise_k), since the spec defines no_rise_k only as all minus rise k; condition re-evaluated is the full PROPOSE condition (hi<=-1 at 6 or 12 and hi<=0.5 at all four h). (4) Rule 5 CLOSE read as: at both h 6 and 12, either (-0.5<=lo and hi<=0.5) or lo>0. (5) Missing interval values make a condition FALSE. (6) F0 offset: both off0 and lfq non-zero required; off0 falls back to first point cfs when missing or 0. F0-p: offset = lfq - interp(prev,0) with no non-zero condition. (7) interp: if two distinct points share an identical ha, the later-found `after` value is returned (avoids divide by zero). (8) In rises, H(a) etc. use reading rule; window ranges inclusive. (9) Y below 500 means < 500 excluded. (10) The hist.cfs check is impossible (not exported). Point of Rocks request failures are not identifiable; candidate filter is all there is. (11) checks.csv also holds tick.porq vs reading(por, porqT) (the spec Check), nws.porq vs reading(por,porT) and tick.lfq vs nws.lfq as extras. (12) Fidelity: usable rows for the pending join taken from all nws_fc rows (pending createdAt is after the scored window); 'page loads' = rows sharing createdAt string; share reported over all page loads. (13) Rule 4 extras: held-minus-backed bootstrap uses two different pair sets per resample (skip if either empty); within-row measure uses the furthest 6h step h' = floor((lastha - T_f)/6)*6 >= 6 with the same offset, truth for h' under the same truth definition; arm names in results: F0_held/F0_backed, F0_48/F0_laststep (subset held_within). (14) results blocks: metrics use block main (6 arms), Rset (7 arms), Rall (F0,R); diffs use block b3/b5, arm R is on the R set (inside), arm R_allhours on main intersect R present. (15) Bootstrap day index: 33 UTC days 25 Nov to 27 Dec from the index files, counts via tabulate; skips = resamples with empty sample.")
writeLines(c("# NOTES (R)", "", paste0("- ", NOTES)), file.path(OUT, "NOTES.md"))
cat("done\n")
print(V[, c("rule", "x", "h", "verdict", "verdict_Y2", "verdict_Y3", "flips")])
print(Cn[Cn$group %in% c("drop", "rows", "out_value(candidates)"), ])
print(rdf); print(summ[, c("id", "rebuilt")])
