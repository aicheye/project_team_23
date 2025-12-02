package com.campusyap.ui.feed

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import org.junit.Rule
import org.junit.Test

class FeedScreenTest {

    @get:Rule
    val composeTestRule = createComposeRule()

    @Test
    fun postItem_displaysContentCorrectly() {
        val post = Post(
            id = "1",
            content = "Test Content",
            timeAgo = "1h ago",
            replyCount = 5,
            score = 10
        )

        composeTestRule.setContent {
            PostItem(post = post)
        }

        composeTestRule.onNodeWithText("Test Content").assertIsDisplayed()
        composeTestRule.onNodeWithText("Score: 10").assertIsDisplayed()
        composeTestRule.onNodeWithText("5 replies").assertIsDisplayed()
        composeTestRule.onNodeWithText("1h ago").assertIsDisplayed()
    }
}
