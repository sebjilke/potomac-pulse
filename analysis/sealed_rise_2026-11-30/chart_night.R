# Chart of the night for the report (plan section 14, step 8):
# card, model before the cap, cap, and Little Falls later, per hourly run of the main-stem window.
# Reads py/runs.csv (identical to r/runs.csv) and writes chart_night.png.
# Run from analysis/sealed_rise_2026-11-30/:  Rscript --vanilla chart_night.R
# Display only: it computes nothing that any count or label rests on.

d <- read.csv("py/runs.csv", stringsAsFactors = FALSE)
d <- d[d$window == "main", ]
d$t <- as.POSIXct(d$t_ms / 1000, origin = "1970-01-01", tz = "UTC")

ink <- "#191919"; ink2 <- "#666666"; grid <- "#e6e6e6"
blue <- "#257de0"; orange <- "#f47230"; capcol <- "#9c9c9c"

png("chart_night.png", width = 1900, height = 1060, res = 170)
par(mar = c(4.2, 4.6, 5.6, 1.2), family = "sans", fg = ink2, col.axis = ink2, col.lab = ink2, bg = "white")

xlim <- range(d$t) + c(-2400, 2400)
ylim <- c(5000, 40000)
plot(d$t, d$P, type = "n", xlim = xlim, ylim = ylim, axes = FALSE, xlab = "", ylab = "", xaxs = "i", yaxs = "i")

# hours with the cap holding: a light wash
cap_on <- d[d$capped == 1, ]
x0 <- min(cap_on$t) - 1800; x1 <- max(cap_on$t) + 1800
rect(x0, ylim[1], x1, ylim[2], col = "#f3f3f3", border = NA)

# grid and axes (hairline, solid, recessive)
yt <- seq(10000, 40000, by = 10000)
abline(h = yt, col = grid, lwd = 1)
axis(2, at = yt, labels = paste0(yt / 1000, "K"), las = 1, lwd = 0, lwd.ticks = 0, line = -0.4, cex.axis = 0.85)
xt <- seq(as.POSIXct("2026-11-28 12:00", tz = "UTC"), as.POSIXct("2026-11-30 12:00", tz = "UTC"), by = "6 hours")
axis(1, at = xt, labels = format(xt, "%H:%M"), lwd = 0, lwd.ticks = 1, col.ticks = grid, cex.axis = 0.8, line = -0.2)
xd <- as.POSIXct(c("2026-11-28 18:00", "2026-11-29 12:00", "2026-11-30 06:00"), tz = "UTC")
mtext(c("28 Nov", "29 Nov", "30 Nov"), side = 1, at = xd, line = 1.9, cex = 0.8, col = ink2)
mtext("start of the hourly run, UTC (Eastern = UTC minus 5 hours)", side = 1, line = 3.0, cex = 0.75, col = ink2)
mtext("cfs", side = 2, line = 3.2, cex = 0.8, col = ink2, las = 0)
abline(h = ylim[1], col = capcol, lwd = 1)

# Little Falls later: band between the faster and the slower clock, then the central clock
ok <- !is.na(d$lf1_short) & !is.na(d$lf1_long)
polygon(c(d$t[ok], rev(d$t[ok])), c(d$lf1_short[ok], rev(d$lf1_long[ok])), col = adjustcolor(ink, alpha.f = 0.10), border = NA)

# the cap (thin, grey), the model before the cap (orange), the card (blue)
lines(d$t, d$cap, col = capcol, lwd = 1.2)
lines(d$t, d$N, col = orange, lwd = 2.2, lend = 1, ljoin = 1)
lines(d$t, d$P, col = blue, lwd = 2.2, lend = 1, ljoin = 1)

# Little Falls later at the central clock: dots with a white ring
points(d$t, d$lf1_central, pch = 21, bg = ink, col = "white", cex = 1.05, lwd = 1.4)

# the line between the runs seen before and not seen before (central clock)
seen_last <- max(d$t[d$t_ms + d$c_central * 3600000 <= 1795917000000])
xs <- seen_last + 1800
segments(xs, ylim[1], xs, 38300, col = ink2, lwd = 1)
text(xs, 39200, "to the right: not seen before (central clock)", adj = c(0.03, 0.5), cex = 0.72, col = ink)

text(xs + 1500, 6300, "grey: cap holding (15 runs)", adj = c(0, 0.5), cex = 0.72, col = ink2)

# direct labels (ink, never the series colour)
i <- which(d$hour == "2026-11-29T03")
text(xs - 3000, 26300, "model before the cap", adj = c(1, 0.5), cex = 0.8, col = ink)
j <- which(d$hour == "2026-11-29T17")
text(d$t[j], d$P[j] - 2600, "card", adj = c(0.5, 0.5), cex = 0.8, col = ink)
k <- which(d$hour == "2026-11-29T23")
text(d$t[k], d$cap[k] + 2300, "cap: 120% of Little Falls at the run", adj = c(0, 0.5), cex = 0.75, col = ink2)
m <- which(d$hour == "2026-11-29T18")
text(d$t[m], 33400, "Little Falls later", adj = c(0.5, 0.5), cex = 0.8, col = ink)

legend("bottomright", inset = c(0.01, 0.135), bty = "n", cex = 0.78, text.col = ink,
       legend = c("card (the number shown)", "model before the cap", "cap: 120% of the Little Falls reading at the run",
                  "Little Falls when that water arrived (central clock)", "the same with the faster and the slower clock"),
       col = c(blue, orange, capcol, "white", NA), lwd = c(2.2, 2.2, 1.2, NA, NA),
       pch = c(NA, NA, NA, 21, 22), pt.bg = c(NA, NA, NA, ink, adjustcolor(ink, alpha.f = 0.10)),
       pt.cex = c(NA, NA, NA, 1.05, 1.6))

title(main = "The rise of 28 to 30 November 2026: the card, the model and Little Falls later", adj = 0, cex.main = 1.0, col.main = ink, line = 3.7, font.main = 2)
mtext("One point per hourly run. Provisional USGS readings. The yardstick is Little Falls later, not a gauge at Great Falls.", side = 3, adj = 0, line = 2.3, cex = 0.75, col = ink2)
mtext("Dots are drawn at the start of the run, not when the water arrived. Where only the blue line shows, the cap was not holding and the card equals the model.", side = 3, adj = 0, line = 1.2, cex = 0.75, col = ink2)
dev.off()
