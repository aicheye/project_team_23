package com.campusyap.ui.feed

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onAllNodesWithText
import com.campusyap.MainActivity
import com.campusyap.test.MockWebServerRule
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.rules.RuleChain

class FeedInstrumentationTest {

    companion object {
        // Posts JSON queued before the MockWebServer starts so first network calls have a response.
        private val POSTS_JSON = """
            {
              "posts": [
                { "id": "p1", "content": "Hello from Mock", "timeAgo": "2h ago", "replyCount": 1, "score": 5 }
              ]
            }
        """.trimIndent()
    }

    private val mockServerRule = MockWebServerRule().apply { enqueueOnStart(200, POSTS_JSON) }
    private val composeTestRule = createAndroidComposeRule<MainActivity>()

    @get:Rule
    val rules: RuleChain = RuleChain.outerRule(mockServerRule).around(composeTestRule)

    @Before
    fun setUp() {
        // base URL is already set by MockWebServerRule when the server starts.
        // Keeping this method empty avoids a late setBaseUrl call that could race
        // with ViewModel/Repository construction.
    }

    @Test
    fun headerShowsHomeLabel() {
        // Basic smoke: ensure the bottom nav label 'Home' is present when the app starts
        composeTestRule.waitForIdle()
        composeTestRule.onNodeWithText("Home", useUnmergedTree = true).assertIsDisplayed()
    }

    @Test
    fun postsFetched_andDisplayed() {
        // Response already pre-enqueued via MockWebServerRule.enqueueOnStart

        // Wait for compose & networking to settle
        composeTestRule.waitForIdle()

        // Wait until the mocked post text appears (gives the view model/network time)
        composeTestRule.waitUntil(timeoutMillis = 10_000) {
            composeTestRule.onAllNodesWithText("Hello from Mock").fetchSemanticsNodes().isNotEmpty()
        }

        // Assert server got a request and UI shows the post
        composeTestRule.waitUntil(timeoutMillis = 10_000) { mockServerRule.requestCount() >= 1 }
        assert(mockServerRule.requestCount() >= 1)
        composeTestRule.onNodeWithText("Hello from Mock").assertIsDisplayed()
    }
}
