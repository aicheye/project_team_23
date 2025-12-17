package com.campusyap.test

import com.campusyap.data.api.RetrofitInstance
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import okhttp3.mockwebserver.RecordedRequest
import org.junit.rules.TestRule
import org.junit.runner.Description
import org.junit.runners.model.Statement
import android.util.Log

/**
 * JUnit TestRule that manages a MockWebServer instance for instrumentation tests.
 * Tests can call `setBaseUrl(server.url("/").toString())` via the app's test hooks (we call
 * `RetrofitInstance.setBaseUrl(...)` from tests) to point network calls to the mock server.
 */
class MockWebServerRule : TestRule {
    private val server = MockWebServer()

    // Responses that tests can add before the server starts so the first app requests
    // (which may happen during Activity/ViewModel construction) have queued responses.
    private val initialResponses = mutableListOf<Pair<Int, String>>()

    val url: String
        get() = server.url("/").toString()

    override fun apply(base: Statement, description: Description): Statement {
        return object : Statement() {
            override fun evaluate() {
                server.start()
                Log.d("MockWebServerRule", "server started at $url")

                // Drain any responses test code asked to enqueue before the server started.
                initialResponses.forEach { (code, body) ->
                    server.enqueue(MockResponse().setResponseCode(code).setBody(body))
                }

                // Ensure the app's RetrofitInstance is pointed to the mock server as soon as it starts.
                RetrofitInstance.setBaseUrl(url)
                Log.d("MockWebServerRule", "RetrofitInstance pointed to mock server: ${RetrofitInstance.getBaseUrl()}")
                try {
                    base.evaluate()
                } finally {
                    server.shutdown()
                    Log.d("MockWebServerRule", "server shutdown")
                }
            }
        }
    }

    fun enqueue(responseCode: Int = 200, body: String = "{}") {
        val resp = MockResponse()
            .setResponseCode(responseCode)
            .setBody(body)
        server.enqueue(resp)
        Log.d("MockWebServerRule", "enqueued response code=$responseCode body=${body.take(80)}")
    }

    /**
     * Enqueue a response to be added when the server starts (useful for responses needed
     * before the Activity/ViewModel runs during rule application).
     */
    fun enqueueOnStart(responseCode: Int = 200, body: String = "{}") {
        initialResponses.add(responseCode to body)
    }

    // Test helpers
    fun requestCount(): Int = server.requestCount

    fun takeRequest(timeoutMillis: Long = 1000): RecordedRequest? {
        return try {
            server.takeRequest(timeoutMillis, java.util.concurrent.TimeUnit.MILLISECONDS)
        } catch (e: InterruptedException) {
            null
        }
    }

    /**
     * Wait until the mock server has seen at least [expected] requests or timeout.
     * Returns true if expected count reached within timeout.
     */
    fun waitForRequestCount(expected: Int = 1, timeoutMillis: Long = 5000): Boolean {
        val deadline = System.currentTimeMillis() + timeoutMillis
        while (System.currentTimeMillis() < deadline) {
            if (server.requestCount >= expected) return true
            try { Thread.sleep(50) } catch (_: InterruptedException) { }
        }
        return server.requestCount >= expected
    }
}
