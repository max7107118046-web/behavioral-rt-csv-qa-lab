#!/usr/bin/env Rscript
# Zero-dependency Base R QA & Stroop Interference Scoring Script
# Usage: Rscript scripts/stroop_interference_qa.R data/sample-stroop-trials.csv

args <- commandArgs(trailingOnly = TRUE)
csv_path <- if (length(args) >= 1) args[1] else "data/sample-stroop-trials.csv"

df <- read.csv(csv_path, stringsAsFactors = FALSE)
req_cols <- c("trial_index", "word", "ink_color", "congruent", "correct_key",
              "response_key", "correct", "rt_ms", "input_mode")
missing_cols <- setdiff(req_cols, names(df))
if (length(missing_cols) > 0) {
  stop(paste("Missing required columns:", paste(missing_cols, collapse = ", ")))
}

df$congruent_flag <- tolower(as.character(df$congruent)) %in% c("1", "true", "yes")
df$correct_flag <- tolower(as.character(df$correct)) %in% c("1", "true", "yes")
df$rt_ms <- as.numeric(df$rt_ms)

n_total <- nrow(df)
n_fast <- sum(df$rt_ms < 150, na.rm = TRUE)
n_slow <- sum(df$rt_ms > 2500, na.rm = TRUE)
n_err  <- sum(!df$correct_flag, na.rm = TRUE)

clean <- df[df$correct_flag & df$rt_ms >= 150 & df$rt_ms <= 2500, ]
cong <- clean$rt_ms[clean$congruent_flag]
incong <- clean$rt_ms[!clean$congruent_flag]

cat("=== Stroop Trial-Level QA Summary ===\n")
cat(sprintf("File: %s\n", csv_path))
cat(sprintf("Total trials: %d | Errors: %d | <150ms fast: %d | >2500ms slow: %d | Retained: %d (%.1f%%)\n",
            n_total, n_err, n_fast, n_slow, nrow(clean), 100 * nrow(clean) / max(n_total, 1)))
cat(sprintf("Input modes present: %s\n", paste(unique(df$input_mode), collapse = ", ")))

if (length(cong) > 0 && length(incong) > 0) {
  eff_mean <- mean(incong) - mean(cong)
  eff_med  <- median(incong) - median(cong)
  cat(sprintf("Congruent RT:   n=%d | mean=%.1f ms | median=%.1f ms | SD=%.1f ms\n",
              length(cong), mean(cong), median(cong), sd(cong)))
  cat(sprintf("Incongruent RT: n=%d | mean=%.1f ms | median=%.1f ms | SD=%.1f ms\n",
              length(incong), mean(incong), median(incong), sd(incong)))
  cat(sprintf("Stroop interference (Incongruent - Congruent): mean=%+.1f ms | median=%+.1f ms\n",
              eff_mean, eff_med))
  if (length(cong) >= 2 && length(incong) >= 2) {
    tt <- t.test(incong, cong, var.equal = FALSE)
    pooled_sd <- sqrt(((length(incong) - 1) * var(incong) + (length(cong) - 1) * var(cong)) /
                      (length(incong) + length(cong) - 2))
    cohens_d <- eff_mean / pooled_sd
    cat(sprintf("Welch t-test: t=%.3f, df=%.2f, p=%.4f | Hedges/Cohen d=%.2f\n",
                tt$statistic, tt$parameter, tt$p.value, cohens_d))
  }
}
