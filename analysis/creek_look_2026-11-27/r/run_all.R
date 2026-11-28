Sys.setlocale("LC_COLLATE", "C")
# run_all.R -- the creek look, R analyst. Run: Rscript --vanilla r/run_all.R (from analysis/creek_look_2026-11-27/)
options(warn = 2, scipen = 0)
T_START <- Sys.time()
.args <- commandArgs(FALSE)
.fa <- sub("^--file=", "", .args[grep("^--file=", .args)])
SCRIPT_DIR <- dirname(normalizePath(.fa))
ROOT <- dirname(SCRIPT_DIR)
setwd(ROOT)
OUT <- SCRIPT_DIR
source(file.path(SCRIPT_DIR, "lib.R"))
source(file.path(SCRIPT_DIR, "unit_tests.R"))
source(file.path(SCRIPT_DIR, "event.R"))

P <- list(
  hourly = "../rising-limb-travel-backtest/hourly_backtest_data_v39.csv",
  drh = "../clock_study_2026-11-27/data/difficult_run_hourly.csv",
  shadow = "../onset_correction_2026-11-25/replay_L/shadow_L.csv",
  units = "../clock_study_2026-11-27/py/units.csv",
  boot = "../onset_correction_2026-11-25/tools/boot_uniforms.csv",
  event = "data/event_15min.csv",
  ticks = "data/tick_log_event.csv",
  events = "../rising-limb-travel-backtest/rising_limb_events_python_v39.csv")

# ---------------------------------------------------------------------------------
# checks infrastructure
CHK_IDS <- c(
  "U01_round", "U02_key", "U03_time", "U04_percentile", "U05_mic", "U06_hourly_read", "U07_event_read",
  "U08_clock", "U09_tau_lags", "U10_B", "U11_floor", "U12_error", "U13_cap", "U14_classes", "U15_volume",
  "U16_placebo", "U17_resample", "U18_boot_index", "U19_periods", "U20_dead", "U21_refute", "U22_shares",
  "U23_label", "U24_creek_group",
  "S01_sha_hourly", "S02_sha_drh", "S03_sha_shadow", "S04_sha_units", "S05_sha_boot", "S06_sha_event",
  "S07_sha_ticks", "S08_sha_events", "S09_sha_ticks_md5", "S10_shadow_rows", "S11_shadow_fields",
  "S12_shadow_grid", "S13_shadow_header", "S14_hourly_rows", "S15_hourly_form", "S16_drh_rows",
  "S17_drh_form", "S18_drh_blank", "S19_units_rows", "S20_units_kinds", "S21_units_periods", "S22_boot",
  "S23_events_rows", "S24_event_rows", "S25_event_series", "S26_event_form", "S27_ticks_rows",
  "S28_ticks_form",
  "E01_log_lf_value", "E02_log_dr_value", "E03_log_lf_absent", "E04_dead_scale", "E05_dead_grid",
  "E06_dead_volume", "E07_a2_grid", "E08_a1_rows", "E09_p0",
  "G01_design_all", "G02_test_all", "G03_design_lf_rising", "G04_test_lf_rising", "G05_design_rl_large",
  "G06_test_rl_large", "G07_design_rl_large_creekfed", "G08_test_rl_large_creekfed",
  "G09_design_rl_large_notcreek", "G10_test_rl_large_notcreek", "G11_design_rl_large_shareunk",
  "G12_test_rl_large_shareunk", "G13_rises", "G14_limb_overlap",
  "B01_lfcap_lfq", "B02_shown_recomputed", "B03_est_counts", "B04_partition", "B05_accounting_steps",
  "B06_floor_partition", "B07_b_monotone", "B08_set_nesting", "B09_creek_nonneg", "B10_interval_order",
  "B11_reading_counts", "B12_both_labels",
  "I01_hard_flag_old", "I02_b_missing", "I03_impossible", "I04_placebo_sets",
  "M01_err15_margin", "M02_err15_exact", "M03_cap_margin", "M04_floor_margin", "M05_round_margin",
  "M06_tau_margin", "M07_lfrise_margin", "M08_creek_margin", "M09_fallsrise_margin")
stopifnot(length(CHK_IDS) == 100)
CK <- list()
write_bytes <- function(path, text) {
  con <- file(path, "wb"); writeBin(charToRaw(text), con); close(con)
}
write_checks <- function() {
  ids <- CHK_IDS[CHK_IDS %in% names(CK)]
  lines <- c("id,description,expected,got,result",
             vapply(ids, function(i) paste(i, i, CK[[i]][1], CK[[i]][2], CK[[i]][3], sep = ","), ""))
  write_bytes(file.path(OUT, "checks.csv"), paste0(paste(lines, collapse = "\n"), "\n"))
}
chk <- function(id, expected, got, info = FALSE) {
  got <- as.character(got); expected <- as.character(expected)
  if (info) { CK[[id]] <<- c("", got, "I"); return(invisible()) }
  res <- if (identical(expected, got)) "P" else "F"
  CK[[id]] <<- c(expected, got, res)
  if (res == "F") {
    write_checks()
    cat("STOP: check failed:", id, "expected", expected, "got", got, "\n")
    quit(save = "no", status = 1)
  }
}
chk_viol <- function(id, n) chk(id, "0", fmtI(n))
tick <- function(msg) cat(sprintf("[%7.1fs] %s\n", as.numeric(difftime(Sys.time(), T_START, units = "secs")), msg))

# ---------------------------------------------------------------------------------
# unit tests
bootfirst <- as.numeric(split_lines(readLines(P$boot, n = 2)[2])[[1]][1])
for (r in run_unit_tests(bootfirst)) chk_viol(r$id, r$v)
tick("unit tests done")

# ---------------------------------------------------------------------------------
# file checks S01-S09
sha_exp <- c(
  hourly = "d1d3f6a515d0c90c1e0bc1b075c6b53977d34aa82e704e163b449785259c8c4f:10133893",
  drh = "fc35a7fc5440823b04cfb287e52d212cc48eef6e7b69489ec8901f1cea17f4e0:2879671",
  shadow = "dcc63931841b537a834962b9a7c60e6edfd3b72b8bd491b43af89bbba0ba5aba:109952178",
  units = "9f912c545d4645b870749a1169dc82a8b08984e412d863a74fd368738040b883:27619",
  boot = "71d75af9b10c1ba4d3d9492f0e07d17497a35e01d3568d9b3ed8ab8fe528d515:13000392",
  event = "90b801c07aad970ca2ffa2208ec07dd91d460bf4f1de29340c16d751cb0a720b:336465",
  ticks = "4b1ac17634482b3b0f7abc6b7b2c5616deaed2b8037feba5225fb09ae0104adf:17320",
  events = "978c6c2f98a522ad98ff54cd3f172df534ed2a4c552a29490739ba0f5d7cac44:24205")
sha_ids <- c(hourly = "S01_sha_hourly", drh = "S02_sha_drh", shadow = "S03_sha_shadow", units = "S04_sha_units",
             boot = "S05_sha_boot", event = "S06_sha_event", ticks = "S07_sha_ticks", events = "S08_sha_events")
for (nm in names(sha_ids)) chk(sha_ids[[nm]], sha_exp[[nm]], sha_str(P[[nm]]))
chk("S09_sha_ticks_md5", "46c312dc79d5f436d03cbe0561cb6df8:17320",
    paste0(unname(tools::md5sum(P$ticks)), ":", file.size(P$ticks)))
tick("sha checks done")

# ---------------------------------------------------------------------------------
# read the files
want <- c("predTs", "predictedCFS", "rawUnc", "corrUsed", "lfCap", "lfQ", "truthDependentHard")
hdr <- split_lines(readLines(P$shadow, n = 1))[[1]]
cnt <- vapply(want, function(n) sum(hdr == n), 0)
chk_viol("S13_shadow_header", sum(cnt != 1))
cc <- rep("NULL", length(hdr)); cc[hdr %in% want] <- "character"
df <- read.csv(P$shadow, header = TRUE, colClasses = cc, quote = "", comment.char = "",
               na.strings = character(0), stringsAsFactors = FALSE, check.names = FALSE)
nR <- nrow(df)
tick("shadow read")
nfs <- count.fields(P$shadow, sep = ",", quote = "", comment.char = "", blank.lines.skip = FALSE)
chk("S10_shadow_rows", 130987, nR)
chk_viol("S11_shadow_fields", sum(nfs[-1] != 87) + (length(nfs) - 1 != nR))
ts <- df$predTs
form_ok <- grepl("^[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T([01][0-9]|2[0-3]):00:00\\.000Z$", ts)
Kall <- hour_key(ts)
seq_ok <- c(Kall[1] == 367421, diff(Kall) == 1)
chk_viol("S12_shadow_grid", sum(!form_ok | !w(seq_ok)) + (Kall[nR] != 498407))
K0 <- Kall[1]

# hourly
lines <- read_text_lines(P$hourly)
hp <- split_lines(lines[-1])
chk("S14_hourly_rows", 130416, length(hp))
h_nf <- lengths(hp)
h_ts <- get_col(hp, 1); h_lf <- get_col(hp, 5); h_br <- get_col(hp, 10); h_se <- get_col(hp, 11)
h_key <- hour_key(h_ts)
numbad <- function(v) { nb <- v != ""; nb & !(grepl(NUM_RE, v) & w(suppressWarnings(as.numeric(v)) > 0)) }
bad <- h_nf != 12 | !grepl("^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:00$", h_ts) |
  !w(c(TRUE, diff(h_key) > 0)) | numbad(h_lf) | numbad(h_br) | numbad(h_se)
chk_viol("S15_hourly_form", sum(bad))
h_ms <- epoch_ms(h_ts)
LFmap <- make_map(h_ms, as.numeric(h_lf))
BRmap <- make_map(h_ms, as.numeric(h_br))
SENmap <- make_map(h_ms, as.numeric(h_se))

# drh
lines <- read_text_lines(P$drh)
dp <- split_lines(lines[-1])
chk("S16_drh_rows", 130987, length(dp))
d_ts <- get_col(dp, 1); d_v <- get_col(dp, 2); d_key <- hour_key(d_ts)
dbad <- lengths(dp) != 2 | !w(c(d_ts[1] == "2011-12-01 05:00", diff(d_key) == 1)) |
  (d_v != "" & !(grepl(NUM_RE, d_v) & w(suppressWarnings(as.numeric(d_v)) >= 0)))
chk_viol("S17_drh_form", sum(dbad) + (lines[1] != "timestamp,dr_discharge") +
           (d_ts[length(d_ts)] != "2026-11-09 23:00"))
chk("S18_drh_blank", "1102:34", paste0(sum(d_v == "" & d_ts < "2020-01-01 00:00"), ":",
                                      sum(d_v == "" & d_ts >= "2020-01-01 00:00")))
DRmap <- make_map(epoch_ms(d_ts), as.numeric(d_v))

# units
lines <- read_text_lines(P$units)
uh <- split_lines(lines[1])[[1]]
up <- split_lines(lines[-1])
ucol <- function(nm) get_col(up, which(uh == nm))
u_id <- ucol("unit_id"); u_kind <- ucol("kind"); u_a <- as.numeric(ucol("a")); u_b <- as.numeric(ucol("b"))
u_period <- ucol("period"); u_share <- ucol("share_lower")
chk("S19_units_rows", 225, length(up))
chk("S20_units_kinds", "53:33:86:53", paste(sum(u_kind == "event"), sum(u_kind == "small"),
                                           sum(u_kind == "bump"), sum(u_kind == "recession"), sep = ":"))
isrise <- u_kind %in% c("event", "small")
chk("S21_units_periods", "36:50", paste(sum(isrise & u_period == "pre2020"), sum(isrise & u_period == "from2020"), sep = ":"))

# boot
lines <- read_text_lines(P$boot)
bh <- split_lines(lines[1])[[1]]
bp <- split_lines(lines[2:2001])
chk("S22_boot", "10000:100", paste0(length(lines) - 1, ":", length(bh)))
boot_mat <- matrix(as.numeric(unlist(bp)), nrow = 2000, byrow = TRUE)
rm(lines)

# events
lines <- read_text_lines(P$events)
eh <- split_lines(lines[1])[[1]]
ep <- split_lines(lines[-1])
efl <- unique(lengths(ep))
chk("S23_events_rows", "87:47", paste0(length(ep), ":", if (length(efl) == 1) efl else "ragged"))
ecol <- function(nm) get_col(ep, which(eh == nm))
ev_id <- ecol("event_id"); ev_t0 <- ecol("event_t0"); ev_class <- ecol("event_class")
ev_rls <- ecol("rl_start"); ev_rle <- ecol("rl_end"); ev_kept <- ecol("kept")

# event readings
lines <- read_text_lines(P$event)
vp <- split_lines(lines[-1])
chk("S24_event_rows", 8654, length(vp))
v_nf <- lengths(vp)
v_t <- get_col(vp, 1); v_site <- get_col(vp, 2); v_par <- get_col(vp, 3); v_val <- get_col(vp, 4)
SKEYS <- c("01638500|00060", "01643000|00060", "01644000|00060", "01644148|00065", "01644280|00060",
           "01645000|00060", "01646000|00060", "01646305|00060", "01646500|00060", "01646500|00065")
v_key <- paste(v_site, v_par, sep = "|")
chk("S25_event_series", "1176:395:392:393:1185:1187:394:1182:1175:1175",
    paste(vapply(SKEYS, function(k) sum(v_key == k), 0), collapse = ":"))
v_r <- epoch_ms(v_t)
vbad <- v_nf != 5 | !grepl("^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}$", v_t) |
  !w(v_r %% 300000 == 0) | !grepl(NUM_RE, v_val)
for (k in SKEYS) {
  idx <- which(v_key == k)
  if (length(idx) > 1) {
    d <- diff(v_r[idx])
    vbad[idx[-1]] <- vbad[idx[-1]] | !w(d > 0) | !w(d <= 3600000)
    vbad[idx[-1]] <- vbad[idx[-1]] | (w(d <= 0)) | w(d > 3600000)
  }
}
chk_viol("S26_event_form", sum(vbad))
SER <- lapply(seq_along(SKEYS), function(i) {
  idx <- which(v_key == SKEYS[i]); sp <- strsplit(SKEYS[i], "|", fixed = TRUE)[[1]]
  list(site = sp[1], param = sp[2], r = v_r[idx], v = as.numeric(v_val[idx]), tt = v_t[idx], vt = v_val[idx])
})

# ticks
lines <- read_text_lines(P$ticks)
th <- split_lines(lines[1])[[1]]
tp <- split_lines(lines[-1])
chk("S27_ticks_rows", 64, length(tp))
tcol <- function(nm) get_col(tp, which(th == nm))
tk <- list(tick = tcol("tick"), due = tcol("due"), ceil_bound = tcol("ceil_bound"))
for (nm in c("lf_q", "lf_qT", "dr_q", "dr_t", "corr_unc", "ceil_lim", "final_cfs")) {
  tk[[paste0(nm, "_raw")]] <- tcol(nm)
  tk[[paste0(nm, "_n")]] <- as.numeric(tk[[paste0(nm, "_raw")]])
}
tbad <- lengths(tp) != 32 | !w(c(TRUE, tk$tick[-1] > tk$tick[-length(tk$tick)])) |
  tk$lf_q_raw == "" | tk$lf_qT_raw == "" | tk$dr_q_raw == "" | tk$dr_t_raw == "" | tk$corr_unc_raw == "" |
  tk$ceil_lim_raw == "" | tk$final_cfs_raw == "" | tk$due == "" | !(tk$ceil_bound %in% c("true", "false"))
chk_viol("S28_ticks_form", sum(tbad))
tick("all inputs read and form-checked")

# ---------------------------------------------------------------------------------
# Part A
EVT <- compute_event(SER, tk)
chk_viol("E01_log_lf_value", EVT$e01)
chk_viol("E02_log_dr_value", EVT$e02)
chk("E03_log_lf_absent", "", fmtI(EVT$e03), info = TRUE)
chk("E04_dead_scale", "", fmtD(EVT$e04), info = TRUE)
chk_viol("E05_dead_grid", EVT$e05)
chk_viol("E06_dead_volume", EVT$e06)
chk("E07_a2_grid", "289:433", EVT$e07)
chk("E08_a1_rows", "232:232", paste0(nrow(EVT$A1), ":", nrow(EVT$A1d)))
chk("E09_p0", "", fmtD(EVT$P0), info = TRUE)
tick("part A done")

# ---------------------------------------------------------------------------------
# Part B: record
vlook <- function(v, pos) {
  r <- rep(NA_real_, length(pos)); ok <- !is.na(pos) & pos >= 1 & pos <= length(v)
  r[ok] <- v[pos[ok]]; r
}
has_est <- df$predictedCFS != "" & df$rawUnc != "" & df$corrUsed != ""
E <- which(has_est); nE <- length(E)
period_all <- period_of(ts)
ts_e <- ts[E]; K_e <- Kall[E]; t_e <- K_e * 3600000.0; per_e <- period_all[E]
pred_e <- as.numeric(df$predictedCFS[E]); raw_e <- as.numeric(df$rawUnc[E]); corr_e <- as.numeric(df$corrUsed[E])
LFcap_all <- as.numeric(df$lfCap)
L_e <- LFcap_all[E]
capc <- cap_calc(raw_e, corr_e, L_e)
u_e <- capc$u; capped_e <- capc$capped; precap_e <- capc$precap; shown_e <- pred_e
mi_e <- month_index(ts_e, per_e)
base_e <- per_e != "burnin"
pd_e <- per_e == "design"; pt_e <- per_e == "test"
PER <- list(design = pd_e, test = pt_e)

chk_viol("B01_lfcap_lfq", sum(df$lfCap[E] != df$lfQ[E]))
chk_viol("B02_shown_recomputed", sum(!w(capc$shown == pred_e)))
chk("B03_est_counts", "129534:60663:60120", paste(nE, sum(pd_e), sum(pt_e), sep = ":"))

# clocks
CLKS <- c("central", "long", "short"); SCNS <- c("floor", "central", "ceiling")
CLK <- list()
for (cl in CLKS) {
  c_h <- clock_c(L_e, cl)
  tau <- t_e + c_h * 3600000.0
  xDR <- tau - lag_dr(c_h); xN <- tau - lag_n(c_h)
  LFt <- Hread(LFmap, tau)
  CLK[[cl]] <- list(tau = tau, xDR = xDR, xN = xN, LFt = LFt, LFok = in_range(LFt), m24 = m24_rec(LFmap, tau))
}
tick("clocks done")
P1 <- p1_build(DRmap)
tick("placebo P1 table built")
Fsrc <- function(src, x) {
  if (src == "real") Hread(DRmap, x) else if (src == "p1") p1_get(P1, x) else Hread(DRmap, x - 336.0 * 3600000.0)
}
SRCS <- c("real", "p1", "p2")
MAIN_IDS <- as.vector(t(outer(CLKS, SCNS, paste, sep = "_")))
LAG_IDS <- c("L1_k1", "L1_k2", "L3_k1", "L3_k2", "L5_k1", "L5_k2")
ALL_IDS <- c(MAIN_IDS, LAG_IDS)
BST <- new.env()
for (src in SRCS) {
  FF <- list()
  for (cl in CLKS) FF[[cl]] <- list(d = Fsrc(src, CLK[[cl]]$xDR), n = Fsrc(src, CLK[[cl]]$xN))
  for (cl in CLKS) for (sc in SCNS)
    assign(paste(src, paste(cl, sc, sep = "_"), sep = "|"), combine_B(FF[[cl]]$d, FF[[cl]]$n, sc), envir = BST)
  for (L in c(1, 3, 5)) {
    x <- CLK$central$tau - L * 3600000.0
    Fx <- Fsrc(src, x)
    assign(paste(src, paste0("L", L, "_k1"), sep = "|"), Fx, envir = BST)
    assign(paste(src, paste0("L", L, "_k2"), sep = "|"), Fx + (2.0 - 1.0) * Fx, envir = BST)
  }
}
tick("B computed")
case_clock <- function(cid) if (cid %in% MAIN_IDS) strsplit(cid, "_", fixed = TRUE)[[1]][1] else "central"
CI <- new.env()
case_info <- function(src, cid) {
  key <- paste(src, cid, sep = "|")
  if (exists(key, envir = CI, inherits = FALSE)) return(get(key, envir = CI))
  cl <- case_clock(cid); cx <- CLK[[cl]]
  B <- get(key, envir = BST)
  Tf <- ifelse(cx$LFok & !is.na(B), cx$LFt - B, NA_real_)
  bset <- base_e & cx$LFok & !is.na(B)
  set <- bset & w(Tf > 0.0)
  r <- list(clock = cl, B = B, Tf = Tf, LFt = cx$LFt, LFok = cx$LFok, m24 = cx$m24, bset = bset, set = set,
            tfpos = w(Tf > 0.0))
  assign(key, r, envir = CI); r
}

# groups
ci_cc <- case_info("real", "central_central")
Tc_e <- ifelse(w(ci_cc$Tf > 0.0), ci_cc$Tf, NA_real_)
Tc_all <- rep(NA_real_, nR); Tc_all[E] <- Tc_e
Tc6 <- vlook(Tc_all, K_e - 6 - K0 + 1)
lf6 <- vlook(LFcap_all, K_e - 6 - K0 + 1)
DRx_c <- Hread(DRmap, CLK$central$xDR)
GRP <- list()
GRP$all <- base_e
GRP$lf_rising <- base_e & !is.na(lf6) & !is.na(L_e) & w(L_e >= 1.10 * lf6)
GRP$falls_rising <- base_e & is_falls_rising(Tc_e, Tc6)
GRP$creek_hours <- base_e & is_creek_hour(DRx_c, CLK$central$LFt)
sel <- which(ev_class == "GATE" & ev_kept == "1")
limbcount <- rep(0, nE)
in_large <- rep(FALSE, nE); in_cf <- rep(FALSE, nE); in_nc <- rep(FALSE, nE); in_unk <- rep(FALSE, nE)
rise_design <- 0; rise_test <- 0; cf <- c(0, 0); nc <- c(0, 0); unk <- c(0, 0)
for (s in sel) {
  rs <- paste0(substr(ev_rls[s], 1, 10), "T", substr(ev_rls[s], 12, 16), ":00.000Z")
  re <- paste0(substr(ev_rle[s], 1, 10), "T", substr(ev_rle[s], 12, 16), ":00.000Z")
  inl <- base_e & ts_e >= rs & ts_e <= re
  limbcount <- limbcount + inl
  ui <- match(paste0("E", ev_id[s]), u_id)
  sh <- if (is.na(ui) || u_share[ui] == "") NA_real_ else as.numeric(u_share[ui])
  pidx <- if (ev_t0[s] < "2020-01-01 00:00") 1 else 2
  if (pidx == 1) rise_design <- rise_design + 1 else rise_test <- rise_test + 1
  in_large <- in_large | inl
  if (is.na(sh)) { in_unk <- in_unk | inl; unk[pidx] <- unk[pidx] + 1
  } else if (sh > 0.15) { in_cf <- in_cf | inl; cf[pidx] <- cf[pidx] + 1
  } else { in_nc <- in_nc | inl; nc[pidx] <- nc[pidx] + 1 }
}
GRP$rl_large <- in_large; GRP$rl_large_creekfed <- in_cf; GRP$rl_large_notcreek <- in_nc
G7 <- c("all", "lf_rising", "falls_rising", "creek_hours", "rl_large", "rl_large_creekfed", "rl_large_notcreek")
G8 <- c(G7, "rl_large_shareunk")
GRP$rl_large_shareunk <- in_unk
nb <- function(g, p) sum(GRP[[g]] & PER[[p]])
gexp <- c(60663, 60120, 4428, 4514, 275, 452, 167, 159, 108, 293, 0, 0)
gids <- c("G01_design_all", "G02_test_all", "G03_design_lf_rising", "G04_test_lf_rising", "G05_design_rl_large",
          "G06_test_rl_large", "G07_design_rl_large_creekfed", "G08_test_rl_large_creekfed",
          "G09_design_rl_large_notcreek", "G10_test_rl_large_notcreek", "G11_design_rl_large_shareunk",
          "G12_test_rl_large_shareunk")
ggrp <- c("all", "all", "lf_rising", "lf_rising", "rl_large", "rl_large", "rl_large_creekfed", "rl_large_creekfed",
          "rl_large_notcreek", "rl_large_notcreek", "rl_large_shareunk", "rl_large_shareunk")
gper <- rep(c("design", "test"), 6)
for (i in 1:12) chk(gids[i], fmtI(gexp[i]), fmtI(nb(ggrp[i], gper[i])))
chk("G13_rises", "8:13:5:5:3:8:0:0", paste(rise_design, rise_test, cf[1], cf[2], nc[1], nc[2], unk[1], unk[2], sep = ":"))
chk_viol("G14_limb_overlap", sum(limbcount >= 2))
tick("groups done")

# ---- row accounting -------------------------------------------------------------
acc <- list()
for (src in SRCS) for (cid in ALL_IDS) {
  ci <- case_info(src, cid)
  d1 <- nR - nE; d2 <- sum(!base_e)
  d3 <- sum(base_e & is.na(ci$LFt)); d4 <- sum(base_e & !is.na(ci$LFt) & !ci$LFok)
  d5 <- sum(base_e & ci$LFok & is.na(ci$B)); d6 <- sum(ci$bset & !ci$tfpos)
  dd <- c(0, d1, d2, d3, d4, d5, d6)
  nm <- c("read", "no_estimate", "burn_in", "lf_truth_missing", "lf_truth_out_of_range", "b_missing",
          "t_falls_not_positive")
  left <- nR
  for (st in 0:6) {
    rin <- if (st == 0) nR else left
    left <- if (st == 0) nR else rin - dd[st + 1]
    acc[[length(acc) + 1]] <- c(paste(src, cid, sep = "_"), fmtI(st), nm[st + 1], fmtI(rin), fmtI(dd[st + 1]), fmtI(left))
  }
}
acc[[length(acc) + 1]] <- c("event_a1", "0", "read", "64", "0", "64")
acc[[length(acc) + 1]] <- c("event_a1", "1", "before_first_run", "64", fmtI(64 - EVT$nruns), fmtI(EVT$nruns))
ACC <- do.call(rbind, acc)

# ---- groups.csv -----------------------------------------------------------------
gr_rows <- list()
for (p in c("design", "test")) for (g in G8) {
  row <- c(p, g, fmtI(nb(g, p)))
  for (cid in MAIN_IDS) row <- c(row, fmtI(sum(GRP[[g]] & PER[[p]] & case_info("real", cid)$set)))
  gr_rows[[length(gr_rows) + 1]] <- row
}
GROUPS <- do.call(rbind, gr_rows)

# ---- floor_check ----------------------------------------------------------------
fc_rows <- list()
for (p in c("design", "test")) for (g in G7) for (cl in CLKS) for (sc in SCNS) {
  ci <- case_info("real", paste(cl, sc, sep = "_"))
  h <- which(ci$bset & GRP[[g]] & PER[[p]])
  imp <- sum(!ci$tfpos[h])
  hs <- h[ci$tfpos[h]]
  st <- floor_state(ci$Tf[hs], ci$m24[hs])
  fc_rows[[length(fc_rows) + 1]] <- c(p, g, cl, sc, fmtI(imp), fmtI(length(hs)), fmtI(sum(st == "ok")),
                                       fmtI(sum(st == "break")), fmtI(sum(st == "unknown")),
                                       fmtI(sum(st == "break" & w(ci$LFt[hs] < ci$m24[hs]))))
}
FLOORCHK <- do.call(rbind, fc_rows)
tick("accounting, groups, floor check done")

# ---- main loop: B2 and B3 stores ------------------------------------------------------
b2_stats <- function(elf, efa, cap) {
  n <- length(elf)
  if (n == 0) return(list(n = 0, ncap = 0))
  nl_lf <- sum(elf <= -15.0); nh_lf <- sum(elf >= 15.0)
  nl_f <- sum(efa <= -15.0); nh_f <- sum(efa >= 15.0)
  list(n = n, ncap = sum(cap), low_lf = (100.0 * nl_lf) / n, high_lf = (100.0 * nh_lf) / n,
       bias_lf = sum(elf) / n, low_falls = (100.0 * nl_f) / n, high_falls = (100.0 * nh_f) / n,
       bias_falls = sum(efa) / n, d_low = (100.0 * (nl_f - nl_lf)) / n,
       d_high = (100.0 * (nh_f - nh_lf)) / n, d_bias = sum(efa - elf) / n)
}
trans_counts <- function(h, elf, efa, st, cap, tlf, m24) {
  a <- elf[h]; b <- efa[h]; s <- st[h]
  bl <- a <= -15.0
  stays <- bl & b <= -15.0
  turns <- bl & b >= 15.0
  wi <- bl & b > -15.0 & b < 15.0
  expl <- wi & s == "ok"
  wbf <- wi & s != "ok"
  wl <- a > -15.0 & a < 15.0
  list(n = length(h), n_bl = sum(bl), n_bl_capped = sum(bl & cap[h]), n_stays = sum(stays),
       n_expl = sum(expl), n_wbf = sum(wbf), n_turns = sum(turns), n_wl = sum(wl),
       n_wth = sum(wl & b >= 15.0), n_wbf_lfb = sum(wbf & w(tlf[h] < m24[h])))
}
B2S <- new.env(); B3S <- new.env()
M01 <- 0; M02 <- 0; M04 <- 0
NUMS <- c("shown", "precap")
for (src in SRCS) for (cid in MAIN_IDS) {
  ci <- case_info(src, cid)
  st <- floor_state(ci$Tf, ci$m24)
  cl <- case_clock(cid); sc <- strsplit(cid, "_", fixed = TRUE)[[1]][2]
  for (nu in NUMS) {
    x <- if (nu == "shown") shown_e else precap_e
    elf <- err(x, ci$LFt); efa <- err(x, ci$Tf)
    if (src == "real") {
      hs <- which(ci$set)
      for (e in list(elf[hs], efa[hs])) {
        M01 <- M01 + sum(abs(abs(e) - 15.0) > 0 & abs(abs(e) - 15.0) < 1e-9)
        M02 <- M02 + sum(abs(e) == 15.0)
      }
    }
    for (p in c("design", "test")) for (g in G7) {
      h <- which(ci$set & GRP[[g]] & PER[[p]])
      key <- paste(src, p, g, nu, cl, sc, sep = "|")
      assign(key, b2_stats(elf[h], efa[h], capped_e[h]), envir = B2S)
      if (g %in% c("lf_rising", "falls_rising", "creek_hours"))
        assign(key, trans_counts(h, elf, efa, st, capped_e, ci$LFt, ci$m24), envir = B3S)
    }
  }
  if (src == "real") {
    hs <- which(ci$set)
    M04 <- M04 + sum(!is.na(ci$m24[hs]) & abs(ci$Tf[hs] - ci$m24[hs]) < 1e-9)
  }
}
tick("B2/B3 computed")

refut <- function(cl, sc) EVT$refuted_key[[paste(cl, sc)]]
note_of <- function(g) if (g == "creek_hours") "creek_by_construction" else ""
# B2_errors
B2COLS <- c("source", "period", "group", "number", "clock", "scenario", "note_id", "refuted_event", "n", "n_capped",
            "low_lf", "high_lf", "bias_lf", "low_falls", "high_falls", "bias_falls", "d_low", "d_high", "d_bias")
rows <- list()
for (src in SRCS) for (p in c("design", "test")) for (g in G7) for (nu in NUMS) for (cl in CLKS) for (sc in SCNS) {
  s <- get(paste(src, p, g, nu, cl, sc, sep = "|"), envir = B2S)
  rows[[length(rows) + 1]] <- c(src, p, g, nu, cl, sc, note_of(g), fmtI(refut(cl, sc)), fmtI(s$n), fmtI(s$ncap),
                                fmtD(s$low_lf), fmtD(s$high_lf), fmtD(s$bias_lf), fmtD(s$low_falls),
                                fmtD(s$high_falls), fmtD(s$bias_falls), fmtD(s$d_low), fmtD(s$d_high), fmtD(s$d_bias))
}
B2 <- do.call(rbind, rows)
# B2_envelope
STATS9 <- c("low_lf", "high_lf", "bias_lf", "low_falls", "high_falls", "bias_falls", "d_low", "d_high", "d_bias")
rows <- list()
for (p in c("design", "test")) for (g in G7) for (nu in NUMS) for (stt in STATS9) {
  vals <- c(); unref <- c()
  for (cl in CLKS) for (sc in SCNS) {
    s <- get(paste("real", p, g, nu, cl, sc, sep = "|"), envir = B2S)
    if (s$n > 0) { vals <- c(vals, s[[stt]]); if (refut(cl, sc) == 0) unref <- c(unref, s[[stt]]) }
  }
  mn <- function(v) if (length(v) == 0) NA_real_ else min(v)
  mx <- function(v) if (length(v) == 0) NA_real_ else max(v)
  rows[[length(rows) + 1]] <- c(p, g, nu, stt, fmtI(length(vals)), fmtD(mn(vals)), fmtD(mx(vals)),
                                fmtI(length(unref)), fmtD(mn(unref)), fmtD(mx(unref)))
}
ENV <- do.call(rbind, rows)
# B3
rows <- list()
for (src in SRCS) for (p in c("design", "test")) for (g in c("lf_rising", "falls_rising", "creek_hours"))
  for (nu in NUMS) for (cl in CLKS) for (sc in SCNS) {
    s <- get(paste(src, p, g, nu, cl, sc, sep = "|"), envir = B3S)
    sh <- function(a) if (s$n_bl == 0) NA_real_ else (100.0 * a) / s$n_bl
    rows[[length(rows) + 1]] <- c(src, p, g, nu, cl, sc, note_of(g), fmtI(refut(cl, sc)), fmtI(s$n), fmtI(s$n_bl),
                                  fmtI(s$n_bl_capped), fmtI(s$n_stays), fmtI(s$n_expl), fmtI(s$n_wbf), fmtI(s$n_turns),
                                  fmtI(s$n_wl), fmtI(s$n_wth), fmtI(s$n_wbf_lfb), fmtD(sh(s$n_stays)), fmtD(sh(s$n_expl)),
                                  fmtD(sh(s$n_wbf)), fmtD(sh(s$n_turns)),
                                  fmtD(if (s$n_wl == 0) NA_real_ else (100.0 * s$n_wth) / s$n_wl))
  }
B3 <- do.call(rbind, rows)
tick("B2/B3/envelope tables built")

# B1 and B4
rows <- list(); rows4 <- list()
for (src in SRCS) for (p in c("design", "test")) for (g in G7) for (sc in SCNS) {
  ci <- case_info(src, paste("central", sc, sep = "_"))
  h <- which(ci$bset & GRP[[g]] & PER[[p]])
  n <- length(h)
  if (n == 0) {
    rows[[length(rows) + 1]] <- c(src, p, g, sc, note_of(g), "0", "", "", "", "", "0", "0", "0", "", "", "")
  } else {
    s <- (ci$B[h] / ci$LFt[h]) * 100.0
    n5 <- sum(s >= 5.0); n10 <- sum(s >= 10.0); n20 <- sum(s >= 20.0)
    rows[[length(rows) + 1]] <- c(src, p, g, sc, note_of(g), fmtI(n), fmtD(med(s)), fmtD(sum(s) / n), fmtD(pct(s, 0.90)),
                                  fmtD(pct(s, 0.99)), fmtI(n5), fmtI(n10), fmtI(n20), fmtD((100.0 * n5) / n),
                                  fmtD((100.0 * n10) / n), fmtD((100.0 * n20) / n))
  }
}
B1 <- do.call(rbind, rows)
for (src in SRCS) for (p in c("design", "test")) for (cl in CLKS) for (sc in SCNS) {
  ci <- case_info(src, paste(cl, sc, sep = "_"))
  h <- which(ci$bset & PER[[p]]); n <- length(h)
  if (n == 0) rows4[[length(rows4) + 1]] <- c(src, p, cl, sc, "0", "", "")
  else rows4[[length(rows4) + 1]] <- c(src, p, cl, sc, fmtI(n), fmtD(sum((ci$B[h] / ci$LFt[h]) * 100.0) / n),
                                       fmtD((100.0 * sum(ci$B[h])) / sum(ci$LFt[h])))
}
B4 <- do.call(rbind, rows4)

# ---- intervals ------------------------------------------------------------------
Cmats <- list()
for (pp in c("design", "test")) {
  B <- if (pp == "design") 85 else 83
  Cm <- matrix(0, 2000, B)
  for (r in 1:2000) Cm[r, ] <- tabulate(boot_block(boot_mat[r, 1:B], B) + 1, nbins = B)
  Cmats[[pp]] <- Cm
}
rows <- list()
for (p in c("design", "test")) for (g in G7) for (nu in NUMS) for (sc in c("floor", "central")) for (stt in c("d_low", "d_high", "d_bias")) {
  ci <- case_info("real", paste("central", sc, sep = "_"))
  h <- which(ci$set & GRP[[g]] & PER[[p]]); n <- length(h)
  if (n == 0) { rows[[length(rows) + 1]] <- c(p, g, nu, sc, stt, "0", "", "", "", "0", "2000"); next }
  x <- if (nu == "shown") shown_e else precap_e
  elf <- err(x, ci$LFt)[h]; efa <- err(x, ci$Tf)[h]
  xi <- if (stt == "d_low") (ifelse(efa <= -15.0, 1, 0) - ifelse(elf <= -15.0, 1, 0)) else
    if (stt == "d_high") (ifelse(efa >= 15.0, 1, 0) - ifelse(elf >= 15.0, 1, 0)) else efa - elf
  B <- if (p == "design") 85 else 83
  blk <- mi_e[h]
  Sj <- vapply(0:(B - 1), function(j) sum(xi[blk == j]), 0.0)
  Nj <- vapply(0:(B - 1), function(j) sum(blk == j), 0.0)
  nd <- draw_num_den(Cmats[[p]], Sj, Nj)
  valid <- nd$den != 0
  nskip <- sum(!valid); nvalid <- 2000 - nskip
  stat <- if (stt == "d_bias") nd$num[valid] / nd$den[valid] else (100.0 * nd$num[valid]) / nd$den[valid]
  point <- if (stt == "d_bias") sum(xi) / n else (100.0 * sum(xi)) / n
  if (nskip > 100) { lo <- NA_real_; hi <- NA_real_ } else { lo <- pct(stat, 0.025); hi <- pct(stat, 0.975) }
  rows[[length(rows) + 1]] <- c(p, g, nu, sc, stt, fmtI(n), fmtD(point), fmtD(lo), fmtD(hi), fmtI(nvalid), fmtI(nskip))
}
INTV <- do.call(rbind, rows)
tick("intervals done")

# ---- listing_rows -------------------------------------------------------------------
rows <- list()
for (kind in c("impossible", "within_breaks_floor")) for (cl in CLKS) for (sc in SCNS) for (p in c("design", "test")) {
  ci <- case_info("real", paste(cl, sc, sep = "_"))
  if (kind == "impossible") {
    h <- which(ci$bset & !ci$tfpos & PER[[p]])
    efa <- rep(NA_real_, length(h))
  } else {
    st <- floor_state(ci$Tf, ci$m24)
    elf_all <- err(shown_e, ci$LFt); efa_all <- err(shown_e, ci$Tf)
    cls <- class_hour(elf_all, efa_all, st)
    h <- which(ci$set & GRP$lf_rising & PER[[p]] & w(cls == "within_breaks_floor"))
    efa <- efa_all[h]
  }
  if (length(h) == 0) next
  elf <- err(shown_e[h], ci$LFt[h])
  lfb <- ifelse(is.na(ci$m24[h]), NA_real_, ifelse(ci$LFt[h] < ci$m24[h], 1, 0))
  if (kind == "impossible") lfb[] <- NA_real_
  rows[[length(rows) + 1]] <- cbind(kind, cl, sc, p, ts_e[h], fmtD(ci$LFt[h]), fmtD(ci$B[h]), fmtD(ci$Tf[h]),
                                    fmtD(ci$m24[h]), fmtD(shown_e[h]), fmtD(elf), fmtD(efa), fmtI(lfb))
}
LIST <- if (length(rows) > 0) do.call(rbind, rows) else matrix("", 0, 13)
colnames(LIST) <- NULL
tick("listing done")

# ---- B5 volume check ------------------------------------------------------------------
rise_idx <- which(isrise)
rows <- list()
for (ui in rise_idx) {
  a <- u_a[ui]; b <- u_b[ui]; hh <- seq(a, b, by = 1); nh <- b - a + 1
  LFh <- mapget(LFmap, hh); SENh <- mapget(SENmap, hh); BRh <- mapget(BRmap, hh)
  tauh <- hh * 3600000.0 + 1350000.0
  sLF <- S_vol(LFh); sSE <- S_vol(SENh); sBR <- S_vol(BRh)
  per <- if (u_period[ui] == "pre2020") "design" else "test"
  for (cl in CLKS) {
    c_h <- clock_c(LFh, cl)
    Fd <- Hread(DRmap, tauh - lag_dr(c_h)); Fn <- Hread(DRmap, tauh - lag_n(c_h))
    for (sc in SCNS) {
      Bh <- combine_B(Fd, Fn, sc)
      sB <- S_vol(Bh)
      enough <- enough_data(sLF$present, nh) && enough_data(sSE$present, nh) &&
        enough_data(sBR$present, nh) && enough_data(sB$present, nh)
      status <- if (!enough) "short_data" else if (sLF$S <= 0.0) "no_rise_volume" else "ok"
      if (status != "ok") {
        rows[[length(rows) + 1]] <- c(u_id[ui], u_kind[ui], per, cl, sc, fmtI(nh), status, "", "", "", "", "", "", "", "")
      } else {
        v_lf <- sLF$S; v_cr <- sSE$S + sBR$S; v_b <- sB$S
        rows[[length(rows) + 1]] <- c(u_id[ui], u_kind[ui], per, cl, sc, fmtI(nh), status, fmtD(v_lf), fmtD(v_cr),
                                      fmtD(v_b), fmtD((100.0 * v_b) / v_lf), fmtI(if (v_b >= 0.10 * v_lf) 1 else 0),
                                      fmtI(if (v_b >= 0.25 * v_lf) 1 else 0), fmtI(if (v_b > v_lf - v_cr) 1 else 0),
                                      fmtI(if (v_lf - v_cr < 0.0) 1 else 0))
      }
    }
  }
}
B5R <- do.call(rbind, rows)
rows <- list()
for (p in c("design", "test")) for (cl in CLKS) for (sc in SCNS) {
  m <- B5R[B5R[, 3] == p & B5R[, 4] == cl & B5R[, 5] == sc, , drop = FALSE]
  okr <- m[, 7] == "ok"
  rows[[length(rows) + 1]] <- c(p, cl, sc, fmtI(nrow(m)), fmtI(sum(okr)), fmtI(sum(!okr)),
                                fmtI(sum(okr & m[, 12] == "1")), fmtI(sum(okr & m[, 13] == "1")),
                                fmtI(sum(okr & m[, 14] == "1")), fmtI(sum(okr & m[, 15] == "1")))
}
B5S <- do.call(rbind, rows)
tick("B5 done")

# ---- reading rule ----------------------------------------------------------------------
LAGCOUNTS <- new.env()
for (src in SRCS) for (lid in LAG_IDS) {
  ci <- case_info(src, lid)
  st <- floor_state(ci$Tf, ci$m24)
  h <- which(ci$set & GRP$lf_rising & pt_e)
  for (nu in NUMS) {
    x <- if (nu == "shown") shown_e else precap_e
    tc <- trans_counts(h, err(x, ci$LFt), err(x, ci$Tf), st, capped_e, ci$LFt, ci$m24)
    assign(paste(src, lid, nu, sep = "|"), tc, envir = LAGCOUNTS)
  }
}
rr_vals <- function(get_s) {                 # get_s(src) -> list(n_bl, n_expl)
  r <- get_s("real"); a <- get_s("p1"); b <- get_s("p2")
  sn <- shares_net(r$n_bl, r$n_expl, a$n_bl, a$n_expl, b$n_bl, b$n_expl)
  list(r = r, a = a, b = b, sn = sn)
}
rr_fields <- function(v) c(fmtI(v$r$n_bl), fmtI(v$r$n_expl), fmtD(v$sn$e), fmtI(v$a$n_bl), fmtI(v$a$n_expl),
                           fmtD(v$sn$p1), fmtI(v$b$n_bl), fmtI(v$b$n_expl), fmtD(v$sn$p2), fmtD(v$sn$net))

RR_MAIN <- list(); RR_LAG <- list(); NETSTR <- list()
for (nu in NUMS) for (cl in CLKS) for (sc in SCNS) {
  v <- rr_vals(function(src) get(paste(src, "test", "lf_rising", nu, cl, sc, sep = "|"), envir = B3S))
  RR_MAIN[[length(RR_MAIN) + 1]] <- c("case_main", nu, cl, sc, "", rr_fields(v), fmtI(refut(cl, sc)), "", "", "", "")
  NETSTR[[paste(nu, cl, sc)]] <- fmtD(v$sn$net)
}
for (nu in NUMS) for (lid in LAG_IDS) {
  v <- rr_vals(function(src) get(paste(src, lid, nu, sep = "|"), envir = LAGCOUNTS))
  RR_LAG[[length(RR_LAG) + 1]] <- c("case_lag", nu, "central", lid, substr(lid, 2, 2), rr_fields(v), "", "", "", "", "")
  NETSTR[[paste(nu, "central", lid)]] <- fmtD(v$sn$net)
}
LAB <- list(); BOTH <- c()
for (nu in NUMS) {
  nf <- vapply(CLKS, function(cl) NETSTR[[paste(nu, cl, "floor")]], "")
  nc <- vapply(CLKS, function(cl) NETSTR[[paste(nu, cl, "central")]], "")
  lm <- label_main(nf, nc)
  LAB[[nu]] <- list(main = lm$label,
                    main_central = label_pair(NETSTR[[paste(nu, "central", "floor")]], NETSTR[[paste(nu, "central", "central")]]),
                    L1 = label_pair(NETSTR[[paste(nu, "central", "L1_k1")]], NETSTR[[paste(nu, "central", "L1_k2")]]),
                    L3 = label_pair(NETSTR[[paste(nu, "central", "L3_k1")]], NETSTR[[paste(nu, "central", "L3_k2")]]),
                    L5 = label_pair(NETSTR[[paste(nu, "central", "L5_k1")]], NETSTR[[paste(nu, "central", "L5_k2")]]))
  BOTH <- c(BOTH, if (lm$both) 1 else 0)
}
RR_LAB <- list()
for (nu in NUMS) for (id in c("main", "main_central", "L1", "L3", "L5")) {
  lab <- LAB[[nu]][[id]]
  d <- if (id == "main") "0" else if (id == "main_central") "" else fmtI(as.numeric(lab != LAB[[nu]]$main))
  dc <- if (id %in% c("main", "main_central")) "" else fmtI(as.numeric(lab != LAB[[nu]]$main_central))
  dn <- if (nu == "shown") "" else fmtI(as.numeric(lab != LAB$shown[[id]]))
  RR_LAB[[length(RR_LAB) + 1]] <- c("label", nu, "", id, rep("", 12), lab, d, dn, dc)
}
RR_ALL <- do.call(rbind, c(RR_MAIN, RR_LAG, RR_LAB))
# the order is row_type, then number, then the cases
ordr <- order(match(RR_ALL[, 1], c("case_main", "case_lag", "label")), match(RR_ALL[, 2], NUMS), seq_len(nrow(RR_ALL)))
RR_ALL <- RR_ALL[ordr, , drop = FALSE]
tick("reading rule done")

# ---- checks needing tables -----------------------------------------------------------
b3n <- function(j) as.numeric(B3[, j])
chk_viol("B04_partition", sum(b3n(12) + b3n(13) + b3n(14) + b3n(15) != b3n(10) | b3n(10) + b3n(16) > b3n(9)))
a2 <- ACC[ACC[, 2] == "2", , drop = FALSE]
ref2 <- a2[a2[, 1] == "real_central_floor", 6]
bad5 <- sum(a2[grepl("^(real|p1|p2)_", a2[, 1]), 6] != ref2)
for (cid in MAIN_IDS) {
  gi <- which(GROUPS[, 2] == "all")
  tot <- sum(as.numeric(GROUPS[gi, 3 + match(cid, MAIN_IDS)]))
  left6 <- as.numeric(ACC[ACC[, 1] == paste0("real_", cid) & ACC[, 2] == "6", 6])
  bad5 <- bad5 + (tot != left6)
}
chk_viol("B05_accounting_steps", bad5)
fcn <- function(j) as.numeric(FLOORCHK[, j])
chk_viol("B06_floor_partition", sum(fcn(7) + fcn(8) + fcn(9) != fcn(6)))
b7 <- 0
for (cl in CLKS) {
  bf <- get(paste0("real|", cl, "_floor"), envir = BST)
  bc <- get(paste0("real|", cl, "_central"), envir = BST)
  be <- get(paste0("real|", cl, "_ceiling"), envir = BST)
  okh <- base_e & !is.na(CLK[[cl]]$LFt) & !is.na(bf) & !is.na(bc) & !is.na(be)
  b7 <- b7 + sum(okh & !(bf <= bc & bc <= be))
}
chk_viol("B07_b_monotone", b7)
b8 <- 0
for (p in c("design", "test")) for (cl in CLKS) {
  g <- GROUPS[GROUPS[, 1] == p & GROUPS[, 2] == "all", , drop = FALSE]
  nf <- as.numeric(g[1, 3 + match(paste(cl, "floor", sep = "_"), MAIN_IDS)])
  nc <- as.numeric(g[1, 3 + match(paste(cl, "central", sep = "_"), MAIN_IDS)])
  ne <- as.numeric(g[1, 3 + match(paste(cl, "ceiling", sep = "_"), MAIN_IDS)])
  b8 <- b8 + (nf < nc) + (nc < ne)
}
chk_viol("B08_set_nesting", b8)
chk_viol("B09_creek_nonneg", sum(DRmap$v < 0.0, na.rm = TRUE) + sum(SER[[7]]$v < 0.0) + sum(SER[[8]]$v < 0.0))
lo_ <- INTV[, 8]; hi_ <- INTV[, 9]
b10 <- sum(lo_ != "" & hi_ != "" & as.numeric(ifelse(lo_ == "", "0", lo_)) > as.numeric(ifelse(hi_ == "", "0", hi_))) +
  sum(as.numeric(INTV[, 10]) + as.numeric(INTV[, 11]) != 2000)
chk_viol("B10_interval_order", b10)
b11 <- 0
mrows <- RR_ALL[RR_ALL[, 1] == "case_main", , drop = FALSE]
for (i in seq_len(nrow(mrows))) {
  j <- which(B3[, 1] == "real" & B3[, 2] == "test" & B3[, 3] == "lf_rising" & B3[, 4] == mrows[i, 2] &
               B3[, 5] == mrows[i, 3] & B3[, 6] == mrows[i, 4])
  b11 <- b11 + (length(j) != 1 || B3[j, 10] != mrows[i, 6] || B3[j, 13] != mrows[i, 7])
}
chk_viol("B11_reading_counts", b11)
chk("B12_both_labels", "", paste(BOTH[1], BOTH[2], sep = ":"), info = TRUE)
chk("I01_hard_flag_old", "", paste(sum(df$truthDependentHard[E] == "1" & pd_e), sum(df$truthDependentHard[E] == "1" & pt_e), sep = ":"), info = TRUE)
chk("I02_b_missing", "", paste(ACC[ACC[, 1] == "real_central_floor" & ACC[, 2] == "5", 5],
                               ACC[ACC[, 1] == "real_central_ceiling" & ACC[, 2] == "5", 5], sep = ":"), info = TRUE)
chk("I03_impossible", "", fmtI(sum(LIST[, 1] == "impossible")), info = TRUE)
i1 <- 0; i2 <- 0
for (cid in ALL_IDS) {
  rs <- case_info("real", cid)$set & GRP$lf_rising & pt_e
  i1 <- i1 + sum(rs & !case_info("p1", cid)$set); i2 <- i2 + sum(rs & !case_info("p2", cid)$set)
}
chk("I04_placebo_sets", "", paste(i1, i2, sep = ":"), info = TRUE)
chk("M01_err15_margin", "", fmtI(M01), info = TRUE)
chk("M02_err15_exact", "", fmtI(M02), info = TRUE)
chk("M03_cap_margin", "", fmtI(sum(base_e & w(abs(u_e - 1.2 * L_e) > 0 & abs(u_e - 1.2 * L_e) < 1e-9 * pmax(1.0, abs(u_e))))), info = TRUE)
chk("M04_floor_margin", "", fmtI(M04), info = TRUE)
chk("M05_round_margin", "", fmtI(sum(base_e & w(abs((u_e + 0.5) - floor((u_e + 0.5) + 0.5)) < 1e-9))), info = TRUE)
tt <- EVT$tau_all
chk("M06_tau_margin", "", fmtI(sum(abs((tt - floor(tt)) - 0.5) < 1e-6)), info = TRUE)
chk("M07_lfrise_margin", "", fmtI(sum(base_e & !is.na(lf6) & w(abs(L_e - 1.10 * lf6) > 0 & abs(L_e - 1.10 * lf6) < 1e-9 * pmax(1.0, abs(L_e))))), info = TRUE)
chk("M08_creek_margin", "", fmtI(sum(base_e & CLK$central$LFok & !is.na(DRx_c) &
                                      w(abs(DRx_c - 0.05 * CLK$central$LFt) < 1e-9 * pmax(1.0, abs(CLK$central$LFt))))), info = TRUE)
chk("M09_fallsrise_margin", "", fmtI(sum(base_e & !is.na(Tc_e) & !is.na(Tc6) &
                                          w(abs(Tc_e - 1.10 * Tc6) < 1e-9 * pmax(1.0, abs(Tc_e))))), info = TRUE)
stopifnot(all(CHK_IDS %in% names(CK)))
tick("all checks done")

# ---- write ---------------------------------------------------------------------------
write_table <- function(name, header, mat, nexp = NA) {
  hv <- strsplit(header, ",", fixed = TRUE)[[1]]
  if (nrow(mat) > 0) stopifnot(ncol(mat) == length(hv))
  if (!is.na(nexp)) stopifnot(nrow(mat) == nexp)
  lines <- c(header, if (nrow(mat) > 0) do.call(paste, c(lapply(seq_len(ncol(mat)), function(j) mat[, j]), sep = ",")))
  write_bytes(file.path(OUT, name), paste0(paste(lines, collapse = "\n"), "\n"))
}
write_table("A1_event_rows.csv", paste(A1_COLS, collapse = ","), unname(EVT$A1), 232)
write_table("A1_deadshape_rows.csv", paste(A1D_COLS, collapse = ","), unname(EVT$A1d), 232)
write_table("A2_volume_share.csv", paste(colnames(EVT$A2), collapse = ","), unname(EVT$A2), 18)
write_table("A3_per_sqmi.csv", paste(colnames(EVT$A3), collapse = ","), unname(EVT$A3), 4)
write_table("A4_peaks.csv", paste(colnames(EVT$A4), collapse = ","), unname(EVT$A4), 10)
write_table("A5_refuted.csv", paste(colnames(EVT$A5), collapse = ","), unname(EVT$A5), 15)
write_table("groups.csv", "period,group,n_base,n_central_floor,n_central_central,n_central_ceiling,n_long_floor,n_long_central,n_long_ceiling,n_short_floor,n_short_central,n_short_ceiling", GROUPS, 16)
write_table("floor_check.csv", "period,group,clock,scenario,n_impossible,n_set,n_floor_ok,n_floor_break,n_floor_unknown,n_break_lf_also_below", FLOORCHK, 126)
write_table("listing_rows.csv", "kind,clock,scenario,period,predTs,t_lf,b,t_falls,m24,shown,e_lf,e_falls,lf_also_below", LIST)
write_table("B1_share.csv", "source,period,group,scenario,note_id,n,median,mean,p90,p99,n_ge5,n_ge10,n_ge20,share_ge5,share_ge10,share_ge20", B1, 126)
write_table("B2_errors.csv", paste(B2COLS, collapse = ","), B2, 756)
write_table("B2_envelope.csv", "period,group,number,stat,n_cases,min_all,max_all,n_cases_unrefuted,min_unrefuted,max_unrefuted", ENV, 252)
write_table("B2_intervals.csv", "period,group,number,scenario,stat,n,point,lo,hi,n_valid,n_skipped", INTV, 168)
write_table("B3_transition.csv", "source,period,group,number,clock,scenario,note_id,refuted_event,n,n_bl,n_bl_capped,n_stays_low,n_explained,n_within_breaks_floor,n_turns_high,n_within_lf,n_within_turn_high,n_within_breaks_floor_lf_below,share_stays_low,share_explained,share_within_breaks_floor,share_turns_high,share_within_turn_high", B3, 324)
write_table("B4_level.csv", "source,period,clock,scenario,n,mean_share,ratio_of_means", B4, 54)
write_table("B5_rises.csv", "unit_id,kind,period,clock,scenario,n_hours,status,v_lf,v_creeks,v_b,b_share,b_ge10,b_ge25,break,rhs_negative", B5R, 774)
write_table("B5_summary.csv", "period,clock,scenario,n_rises,n_usable,n_unusable,n_b_ge10,n_b_ge25,n_break,n_rhs_negative", B5S, 18)
write_table("reading_rule.csv", "row_type,number,clock,scenario,lag_h,n_bl,n_expl,explained_share,n_bl_p1,n_expl_p1,p1_share,n_bl_p2,n_expl_p2,p2_share,net_share,refuted_event,label,label_differs,label_differs_number,label_differs_central", RR_ALL, 40)
write_table("row_accounting.csv", "scope,step,condition,rows_in,rows_dropped,rows_left", ACC, 317)
write_checks()
tick("files written")
OUTFILES <- c("A1_event_rows.csv", "A1_deadshape_rows.csv", "A2_volume_share.csv", "A3_per_sqmi.csv", "A4_peaks.csv",
              "A5_refuted.csv", "groups.csv", "floor_check.csv", "listing_rows.csv", "B1_share.csv", "B2_errors.csv",
              "B2_envelope.csv", "B2_intervals.csv", "B3_transition.csv", "B4_level.csv", "B5_rises.csv",
              "B5_summary.csv", "reading_rule.csv", "checks.csv", "row_accounting.csv")
for (f in OUTFILES) {
  p <- file.path(OUT, f)
  cat(sprintf("%s  %s  bytes=%d  rows=%d\n", unname(tools::sha256sum(p)), f, file.size(p), length(readLines(p)) - 1))
}
cat("DONE\n")
