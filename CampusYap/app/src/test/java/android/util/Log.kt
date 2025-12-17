// Test stub for android.util.Log to avoid "Method ... not mocked" runtime errors in JVM unit tests.
package android.util

object Log {
    @JvmStatic
    fun d(tag: String?, msg: String?): Int = 0

    @JvmStatic
    fun e(tag: String?, msg: String?): Int = 0

    @JvmStatic
    fun e(tag: String?, msg: String?, tr: Throwable?): Int = 0

    @JvmStatic
    fun wtf(tag: String?, msg: String?): Int = 0

    @JvmStatic
    fun i(tag: String?, msg: String?): Int = 0

    @JvmStatic
    fun w(tag: String?, msg: String?): Int = 0

    @JvmStatic
    fun v(tag: String?, msg: String?): Int = 0
}

