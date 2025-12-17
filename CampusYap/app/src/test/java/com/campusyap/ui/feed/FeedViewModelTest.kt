package com.campusyap.ui.feed

import android.app.Application
import com.campusyap.data.repository.PostRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.mockito.Mock
import org.mockito.Mockito.`when`
import org.mockito.MockitoAnnotations

@OptIn(ExperimentalCoroutinesApi::class)
class FeedViewModelTest {

    @Mock
    private lateinit var repository: PostRepository

    @Mock
    private lateinit var application: Application

    private lateinit var viewModel: FeedViewModel

    private val testDispatcher = UnconfinedTestDispatcher()

    @Before
    fun setup() {
        MockitoAnnotations.openMocks(this)
        Dispatchers.setMain(testDispatcher)
        viewModel = FeedViewModel(application, repository)
    }

    @After
    fun tearDown() {
        Dispatchers.resetMain()
    }

    @Test
    fun `refreshPosts updates uiState with posts on success`() = runTest {
        // Arrange
        val mockPosts = listOf(
            Post("1", "Content 1", "1h ago", 5, 10),
            Post("2", "Content 2", "2h ago", 2, 5)
        )
        `when`(repository.getPosts(43.4723, -80.5449)).thenReturn(Result.success(mockPosts))

        // Act
        viewModel.refreshPosts()

        // Assert
        val state = viewModel.uiState.value
        assertFalse(state.isLoading)
        assertEquals(mockPosts, state.posts)
        assertEquals(null, state.errorMessage)
    }

    @Test
    fun `refreshPosts updates uiState with error on failure`() = runTest {
        // Arrange
        val errorMessage = "Network Error"
        `when`(repository.getPosts(43.4723, -80.5449)).thenReturn(Result.failure(Exception(errorMessage)))

        // Act
        viewModel.refreshPosts()

        // Assert
        val state = viewModel.uiState.value
        assertFalse(state.isLoading)
        assertTrue(state.posts.isEmpty())
        assertEquals(errorMessage, state.errorMessage)
    }
}
