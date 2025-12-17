package android.text.format

object DateUtils {
    const val FORMAT_ABBREV_RELATIVE = 0
    const val MINUTE_IN_MILLIS = 60000L

    @JvmStatic
    fun getRelativeTimeSpanString(time: Long, now: Long, minResolution: Long, flags: Int): CharSequence {
        val diff = now - time
        if (diff >= MINUTE_IN_MILLIS) {
            val minutes = diff / MINUTE_IN_MILLIS
            return "$minutes minutes ago"
        }
        return "Just now"
    }
}
