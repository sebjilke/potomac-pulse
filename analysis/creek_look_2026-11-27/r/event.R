# event.R -- Part A of the specification (section 6): the event, 24 to 28 November 2026.
# compute_event(SER, tk) returns the tables (character matrices) and the values the checks need.
# SER: list of ten series (1.2 order), each list(site, param, r, v, tt, vt)
# tk : list of character columns of `ticks` (all 64 rows) plus numeric versions

EV_CLOCKS <- c("central", "long", "short")
A1_COLS <- c("tick", "clock", "c_hours", "tau", "lf_q", "lf_age_min", "lf_at_t", "lf_rising", "dr_q",
             "dr_age_min", "dr_part", "n_part", "t_lf", "m24", "shown", "precap", "ceil_lim", "capped",
             "b_floor", "share_floor", "tf_floor", "state_floor", "b_central", "share_central",
             "tf_central", "state_central", "b_ceiling", "share_ceiling", "tf_ceiling", "state_ceiling",
             "e_shown_lf", "e_precap_lf", "e_shown_falls_floor", "e_precap_falls_floor",
             "e_shown_falls_central", "e_precap_falls_central", "e_shown_falls_ceiling",
             "e_precap_falls_ceiling")
A1D_COLS <- c("tick", "clock", "c_hours", "tau", "t_lf", "n_dead", "b_central", "share_central",
              "tf_central", "state_central", "e_shown_falls_central", "e_precap_falls_central",
              "b_ceiling", "share_ceiling", "tf_ceiling", "state_ceiling", "e_shown_falls_ceiling",
              "e_precap_falls_ceiling")

# per-scenario columns from B, truth, floor, numbers
scen_block <- function(B, t_lf, m24, shown, precap) {
  tf <- t_lf - B
  share <- (B / t_lf) * 100.0
  st <- floor_state(tf, m24)
  es <- err(shown, tf); es[!w(tf > 0)] <- NA_real_
  ep <- err(precap, tf); ep[!w(tf > 0)] <- NA_real_
  list(b = B, share = share, tf = tf, state = st, es = es, ep = ep)
}

compute_event <- function(SER, tk) {
  LFev <- function(x) Eread(SER[[9]], x)
  DRev <- function(x) Eread(SER[[7]], x)
  DEADev <- function(x) Eread(SER[[8]], x)
  out <- list()

  # ---- runs -----------------------------------------------------------------
  n64 <- length(tk$tick)
  t64 <- epoch_ms(tk$tick)
  Q64 <- tk$lf_q_n
  rising64 <- rep(NA_real_, n64)
  for (i in seq_len(n64)) {
    if (i > 6) {
      if (!(abs((t64[i] - t64[i - 6]) - 21600000.0) > 600000.0))
        rising64[i] <- if (Q64[i] >= 1.10 * Q64[i - 6]) 1 else 0
    }
  }
  runs <- which(tk$tick >= "2026-11-25T18:00:00.000Z")
  nr <- length(runs)
  t <- t64[runs]; Q <- Q64[runs]
  dueMs <- epoch_ms(tk$due[runs])
  shown <- tk$final_cfs_n[runs]; precap <- tk$corr_unc_n[runs]
  ceil_lim <- tk$ceil_lim_n[runs]
  capped <- ifelse(tk$ceil_bound[runs] == "true", 1, 0)
  lf_qT <- tk$lf_qT_n[runs]
  dr_q <- tk$dr_q_n[runs]; dr_t <- tk$dr_t_n[runs]
  lf_age <- (t - lf_qT) / 60000.0
  dr_age <- (t - dr_t) / 60000.0
  lf_at_t <- LFev(t)
  rising <- rising64[runs]
  rlast9 <- SER[[9]]$r[length(SER[[9]]$r)]

  # ---- Dead Run shape (6.2) ---------------------------------------------------
  x0d <- epoch_ms("2026-11-26 00:00")
  g <- x0d + 300000.0 * (0:576)
  DR0 <- DRev(x0d); Dead0 <- DEADev(x0d)
  dgr <- DRev(g); dgd <- DEADev(g)
  e05 <- sum(is.na(dgr) | is.na(dgd))
  usedr <- !is.na(dgr)
  usedd <- !is.na(dgd)
  V_DR <- sum(pmax(0.0, dgr[usedr] - DR0)) / 12.0
  V_Dead <- sum(pmax(0.0, dgd[usedd] - Dead0)) / 12.0
  e06 <- (is.na(V_Dead) || V_Dead <= 0.0) + is.na(DR0) + is.na(Dead0)
  sscale <- V_DR / V_Dead
  Ndead <- function(x) Ndead_fn(DR0, sscale, Dead0, DEADev(x))
  out$e04 <- sscale; out$e05 <- e05; out$e06 <- e06
  out$V_DR <- V_DR; out$V_Dead <- V_Dead

  # ---- A1 and the dead shape file -----------------------------------------------
  A1 <- matrix("", nr * 4, length(A1_COLS), dimnames = list(NULL, A1_COLS))
  A1d <- matrix("", nr * 4, length(A1D_COLS), dimnames = list(NULL, A1D_COLS))
  tau_all <- numeric(0)
  clocks4 <- c(EV_CLOCKS, "app")
  tau_by_clock <- list()
  for (ci in 1:4) {
    cl <- clocks4[ci]
    ri <- seq(ci, nr * 4, by = 4)
    if (cl != "app") {
      c_h <- clock_c(Q, cl); tau <- t + c_h * 3600000.0
    } else {
      c_h <- (dueMs - t) / 3600000.0; tau <- dueMs
    }
    tau_by_clock[[cl]] <- tau
    t_lf <- LFev(tau)
    e_shown_lf <- err(shown, t_lf); e_precap_lf <- err(precap, t_lf)
    base <- list(tick = tk$tick[runs], clock = rep(cl, nr), c_hours = fmtD(c_h), tau = ms_to_text(tau),
                 lf_q = fmtD(Q), lf_age_min = fmtD(lf_age), lf_at_t = fmtD(lf_at_t),
                 lf_rising = fmtI(rising), dr_q = fmtD(dr_q), dr_age_min = fmtD(dr_age),
                 t_lf = fmtD(t_lf), shown = fmtD(shown), precap = fmtD(precap),
                 ceil_lim = fmtD(ceil_lim), capped = fmtI(capped),
                 e_shown_lf = fmtD(e_shown_lf), e_precap_lf = fmtD(e_precap_lf))
    for (nm in names(base)) A1[ri, nm] <- base[[nm]]
    for (nm in c("tick", "clock", "c_hours", "tau", "t_lf")) A1d[ri, nm] <- base[[nm]]
    if (cl != "app") {
      lagd <- lag_dr(c_h); lagn <- lag_n(c_h)
      xDR <- tau - lagd; xN <- tau - lagn
      dr_part <- DRev(xDR); n_part <- DRev(xN)
      m24 <- m24_ev(SER[[9]], tau)
      m24[w(tau > rlast9) | is.na(t_lf)] <- NA_real_
      A1[ri, "dr_part"] <- fmtD(dr_part); A1[ri, "n_part"] <- fmtD(n_part)
      A1[ri, "m24"] <- fmtD(m24)
      for (sc in c("floor", "central", "ceiling")) {
        B <- combine_B(dr_part, n_part, sc)
        sb <- scen_block(B, t_lf, m24, shown, precap)
        A1[ri, paste0("b_", sc)] <- fmtD(sb$b)
        A1[ri, paste0("share_", sc)] <- fmtD(sb$share)
        A1[ri, paste0("tf_", sc)] <- fmtD(sb$tf)
        A1[ri, paste0("state_", sc)] <- sb$state
        A1[ri, paste0("e_shown_falls_", sc)] <- fmtD(sb$es)
        A1[ri, paste0("e_precap_falls_", sc)] <- fmtD(sb$ep)
      }
      # dead shape view
      n_dead <- Ndead(xN)
      A1d[ri, "n_dead"] <- fmtD(n_dead)
      for (sc in c("central", "ceiling")) {
        B <- dr_part + (KSC[[sc]] - 1.0) * n_dead
        sb <- scen_block(B, t_lf, m24, shown, precap)
        A1d[ri, paste0("b_", sc)] <- fmtD(sb$b)
        A1d[ri, paste0("share_", sc)] <- fmtD(sb$share)
        A1d[ri, paste0("tf_", sc)] <- fmtD(sb$tf)
        A1d[ri, paste0("state_", sc)] <- sb$state
        A1d[ri, paste0("e_shown_falls_", sc)] <- fmtD(sb$es)
        A1d[ri, paste0("e_precap_falls_", sc)] <- fmtD(sb$ep)
      }
    }
  }
  out$A1 <- A1; out$A1d <- A1d
  out$tau_all <- unlist(tau_by_clock)
  out$n_dead_max <- NA_real_
  nd <- A1d[, "n_dead"]; nd <- nd[nd != ""]
  if (length(nd) > 0) out$n_dead_max <- max(as.numeric(nd))

  # ---- A5 (6.5), computed before A2 ----------------------------------------------
  x0 <- epoch_ms("2026-11-26 12:00")
  xend <- epoch_ms("2026-11-28 00:00")
  P0 <- LFev(x0)
  tj <- epoch_ms("2026-11-25 12:00") + 300000.0 * (0:720)
  Qj <- LFev(tj)
  xi433 <- x0 + 300000.0 * (0:432)
  Qi <- LFev(xi433)
  a5rows <- list()
  views <- list(list(view = "main", cases = list(c("central", "floor"), c("central", "central"),
                                                  c("central", "ceiling"), c("long", "floor"),
                                                  c("long", "central"), c("long", "ceiling"),
                                                  c("short", "floor"), c("short", "central"),
                                                  c("short", "ceiling"))),
                list(view = "dead_shape", cases = list(c("central", "central"), c("central", "ceiling"),
                                                       c("long", "central"), c("long", "ceiling"),
                                                       c("short", "central"), c("short", "ceiling"))))
  Bfun <- function(view, sc, xDR, xN) {
    if (sc == "floor") return(DRev(xDR))
    Fd <- DRev(xDR)
    Nf <- if (view == "main") DRev(xN) else Ndead(xN)
    Fd + (KSC[[sc]] - 1.0) * Nf
  }
  A5 <- matrix("", 0, 14)
  refuted_key <- list()
  for (vw in views) {
    for (cs in vw$cases) {
      cl <- cs[1]; sc <- cs[2]
      c_h <- clock_c(Qj, cl); tau <- tj + c_h * 3600000.0
      xDR <- tau - lag_dr(c_h); xN <- tau - lag_n(c_h)
      TLF <- LFev(tau)
      B <- Bfun(vw$view, sc, xDR, xN)
      miss <- is.na(Qj) | is.na(TLF) | is.na(B)
      outside <- !miss & (tau < x0 | tau > xend)
      ev <- !miss & !outside
      Tf <- TLF - B
      below <- ev & w(Tf < P0)
      n_below <- sum(below)
      refuted <- if (n_below > 12) 1 else 0
      n_lfalone <- sum(ev & w(TLF < P0))
      # truth grid
      c_i <- clock_c(Qi, cl)
      TLFi <- LFev(xi433)
      Bi <- Bfun(vw$view, sc, xi433 - lag_dr(c_i), xi433 - lag_n(c_i))
      Tfi <- TLFi - Bi
      n_tg <- sum(w(Tfi < P0))
      if (any(ev)) {
        mtf <- min(Tf[ev]); first <- which(ev & Tf == mtf)[1]
        min_tf <- mtf; min_tau <- ms_to_text(tau[first])
      } else { min_tf <- NA_real_; min_tau <- "" }
      A5 <- rbind(A5, c(vw$view, cl, sc, fmtI(sum(outside)), fmtI(sum(miss)), fmtI(sum(ev)),
                        fmtI(n_below), fmtI(5 * n_below), fmtI(n_lfalone), fmtI(n_tg), fmtD(P0),
                        fmtD(min_tf), min_tau, fmtI(refuted)))
      if (vw$view == "main") refuted_key[[paste(cl, sc)]] <- refuted
    }
  }
  colnames(A5) <- c("view", "clock", "scenario", "n_outside", "n_missing", "n_eval", "n_below",
                    "minutes_below", "n_below_lf_alone", "n_below_truthgrid", "p0", "min_tf", "min_tau",
                    "refuted")
  out$A5 <- A5; out$refuted_key <- refuted_key; out$P0 <- P0

  # ---- A2 (6.3) ---------------------------------------------------------------
  e1 <- epoch_ms("2026-11-27 12:00"); e2 <- epoch_ms("2026-11-28 00:00")
  LF0 <- LFev(x0); DR0b <- DRev(x0)
  A2 <- matrix("", 0, 9)
  grid_n <- c()
  for (en in c(e1, e2)) {
    npt <- (en - x0) / 300000.0
    xi <- x0 + 300000.0 * (0:npt)
    grid_n <- c(grid_n, length(xi))
    LFx <- LFev(xi)
    for (cl in EV_CLOCKS) {
      c_h <- clock_c(LFx, cl)
      dr1 <- DRev(xi - lag_dr(c_h)); dr2 <- DRev(xi - lag_n(c_h))
      for (sc in c("floor", "central", "ceiling")) {
        term <- if (sc == "floor") pmax(0.0, dr1 - DR0b) else
          pmax(0.0, dr1 - DR0b) + (KSC[[sc]] - 1.0) * pmax(0.0, dr2 - DR0b)
        used <- !is.na(term) & !is.na(LFx) & !is.na(LF0)
        V_B <- sum(term[used]) / 12.0
        V_LF <- sum(pmax(0.0, LFx[used] - LF0)) / 12.0
        share <- if (is.na(V_LF) || V_LF <= 0.0) NA_real_ else (100.0 * V_B) / V_LF
        A2 <- rbind(A2, c(ms_to_text(en), cl, sc, fmtI(sum(used)), fmtI(length(xi) - sum(used)),
                          fmtD(V_LF), fmtD(V_B), fmtD(share), fmtI(refuted_key[[paste(cl, sc)]])))
      }
    }
  }
  colnames(A2) <- c("end", "clock", "scenario", "n_grid", "n_skipped", "v_lf", "v_b", "share", "refuted")
  out$A2 <- A2; out$e07 <- paste(grid_n, collapse = ":")

  # ---- A3 ---------------------------------------------------------------------
  A3 <- matrix("", 0, 7)
  a3 <- list(list("Dead Run", 8, 2.05), list("Difficult Run", 7, 57.8),
             list("Seneca Creek", 6, 101.0), list("Broad Run", 5, 76.1))
  for (a in a3) {
    S <- SER[[a[[2]]]]
    S0 <- Eread(S, x0d)
    vals <- Eread(S, g)
    used <- !is.na(vals) & !is.na(S0)
    V <- sum(pmax(0.0, vals[used] - S0)) / 12.0
    A3 <- rbind(A3, c(a[[1]], S$site, fmtD(a[[3]]), fmtI(sum(used)), fmtI(length(g) - sum(used)),
                      fmtD(V), fmtD(V / a[[3]])))
  }
  colnames(A3) <- c("series", "site", "area_sqmi", "n_grid", "n_skipped", "v_cfs_hours", "per_sqmi_cfs_hours")
  out$A3 <- A3

  # ---- A4 ---------------------------------------------------------------------
  A4 <- matrix("", 0, 8)
  for (S in SER) {
    n <- length(S$v); mx <- max(S$v); pk <- which(S$v == mx)[1]
    A4 <- rbind(A4, c(S$site, S$param, fmtI(n), S$tt[1], S$tt[n], fmtD(mx), S$tt[pk],
                      fmtI(if (pk == n) 1 else 0)))
  }
  colnames(A4) <- c("site", "parameter", "n_readings", "first_time", "last_time", "peak_value",
                    "peak_time", "peak_is_last")
  out$A4 <- A4

  # ---- values for checks E01 to E03 ------------------------------------------------
  s9 <- SER[[9]]; s7 <- SER[[7]]
  lfqT <- tk$lf_qT_n; lfq <- tk$lf_q_n
  e01 <- 0; e03 <- 0
  for (i in seq_len(n64)) {
    m <- match(lfqT[i], s9$r)
    if (is.na(m)) e03 <- e03 + 1 else if (lfq[i] != s9$v[m]) e01 <- e01 + 1
  }
  e02 <- 0
  for (i in seq_len(n64)) {
    m <- match(tk$dr_t_n[i], s7$r)
    if (is.na(m) || tk$dr_q_n[i] != s7$v[m]) e02 <- e02 + 1
  }
  out$e01 <- e01; out$e02 <- e02; out$e03 <- e03
  out$nruns <- nr
  out
}
