package com.example.campusyap.utils

import android.text.format.DateUtils
import java.time.OffsetDateTime

fun formatRelativeTime(isoString: String): String {
    return try {
        val time = OffsetDateTime.parse(isoString).toInstant().toEpochMilli()
        val now = System.currentTimeMillis()

        DateUtils.getRelativeTimeSpanString(
            time,
            now,
            DateUtils.MINUTE_IN_MILLIS,
            DateUtils.FORMAT_ABBREV_RELATIVE
        ).toString()

    } catch (e: Exception) {
        "unknown"
    }
}
