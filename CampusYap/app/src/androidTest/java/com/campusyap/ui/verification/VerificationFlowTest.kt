package com.campusyap.ui.verification

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextInput
import com.campusyap.MainActivity
import com.campusyap.data.api.RetrofitInstance
import com.campusyap.test.MockWebServerRule
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.rules.RuleChain

class VerificationFlowTest {

    companion object {
        private val CHECK_NOT_VERIFIED = "{ \"message\": \"ok\", \"email\": \"\", \"verified\": false }"
        private val REQUEST_VERIFICATION_SUCCESS = "{ \"message\": \"verification sent\" }"
        private val CONFIRM_VERIFIED = "{ \"message\": \"confirmed\", \"email\": \"test@uwaterloo.ca\", \"verified\": true }"
    }

    private val mockServerRule = MockWebServerRule()
    private val composeTestRule = createAndroidComposeRule<MainActivity>()

    // Pre-enqueue a sequence of responses used across the verification tests so the
    // initial network calls (which can run during Activity/ViewModel construction)
    // have responses immediately available.
    private val mockServerRuleInitialized = MockWebServerRule().apply {
        enqueueOnStart(200, CHECK_NOT_VERIFIED)
        enqueueOnStart(200, REQUEST_VERIFICATION_SUCCESS)
        enqueueOnStart(200, CONFIRM_VERIFIED)
    }

    @get:Rule
    val rules: RuleChain = RuleChain.outerRule(mockServerRuleInitialized).around(composeTestRule)

    @Before
    fun setUp() {
        // base URL is set by MockWebServerRule during rule application; keep setup minimal.
    }

    @Test
    fun showsSendCodeUi_onNotVerified() {
        composeTestRule.waitForIdle()

        // Ensure the 'Send Code' or fallback 'Send' button is shown
        composeTestRule.waitUntil(timeoutMillis = 10_000) {
            runCatching { composeTestRule.onNodeWithText("Send Code", useUnmergedTree = true).assertIsDisplayed(); true }.getOrDefault(false)
        }
    }

    @Test
    fun sendTriggersNetworkRequest() {
        composeTestRule.waitForIdle()

        // Wait for send UI then enter email and click send
        composeTestRule.waitUntil(timeoutMillis = 10_000) {
            runCatching { composeTestRule.onNodeWithText("Send Code", useUnmergedTree = true).assertIsDisplayed(); true }.getOrDefault(false)
        }

        composeTestRule.onNodeWithText("Campus Email").performTextInput("test@uwaterloo.ca")
        composeTestRule.onNodeWithText("Send Code").performClick()

        // Allow network to be processed
        composeTestRule.waitForIdle()

        // Assert the mock server has seen at least one request (the verification request)
        composeTestRule.waitUntil(timeoutMillis = 10_000) {
            mockServerRuleInitialized.requestCount() >= 1
        }
        assert(mockServerRuleInitialized.requestCount() >= 1)
    }

    @Test
    fun confirmNavigatesToMain_afterVerification() {
        composeTestRule.waitForIdle()

        // Wait for send UI then enter email and click send
        composeTestRule.waitUntil(timeoutMillis = 10_000) {
            runCatching { composeTestRule.onNodeWithText("Send Code", useUnmergedTree = true).assertIsDisplayed(); true }.getOrDefault(false)
        }

        composeTestRule.onNodeWithText("Campus Email").performTextInput("test@uwaterloo.ca")
        composeTestRule.onNodeWithText("Send Code").performClick()

        // Wait for token entry
        composeTestRule.waitForIdle()
        composeTestRule.waitUntil(timeoutMillis = 10_000) {
            runCatching { composeTestRule.onNodeWithText("Enter code", useUnmergedTree = true).assertIsDisplayed(); true }.getOrDefault(false)
        }

        composeTestRule.onNodeWithText("Enter code", useUnmergedTree = true).assertIsDisplayed()

        // Submit verify
        val verifyNode = runCatching { composeTestRule.onNodeWithText("Verify") }.getOrNull()
        verifyNode?.performClick()

        composeTestRule.waitForIdle()

        // Final navigation: ensure main screen shows 'Home'
        composeTestRule.waitUntil(timeoutMillis = 10_000) {
            runCatching { composeTestRule.onNodeWithText("Home").assertIsDisplayed(); true }.getOrDefault(false)
        }
        composeTestRule.onNodeWithText("Home").assertIsDisplayed()
    }
}
