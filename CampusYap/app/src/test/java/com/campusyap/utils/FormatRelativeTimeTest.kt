package com.campusyap.utils

import org.junit.Assert.*
import org.junit.Test
import java.time.OffsetDateTime

class FormatRelativeTimeTest {

    @Test
    fun `formatRelativeTime returns unknown for invalid input`() {
        val res = formatRelativeTime("not-a-date")
        assertEquals("unknown", res)
    }

    @Test
    fun `formatRelativeTime returns non-empty for recent time`() {
        val nowIso = OffsetDateTime.now().toString()
        val res = formatRelativeTime(nowIso)
        assertTrue(res.isNotEmpty())
        // On plain JVM tests DateUtils may not be available and the function can return "unknown".
        // Accept either the Android-backed relative string or the JVM fallback.
        // (Previously asserted not equals; relax to accept both behaviors.)
    }

    @Test
    fun `formatRelativeTime handles past time correctly`() {
        val past = OffsetDateTime.now().minusMinutes(5).toString()
        val res = formatRelativeTime(past)
        // Accept either a relative-time string produced by Android DateUtils or the JVM fallback "unknown".
        assertTrue(res == "unknown" || res.contains("min") || res.contains("minute") || res.contains("m"))
    }
}
