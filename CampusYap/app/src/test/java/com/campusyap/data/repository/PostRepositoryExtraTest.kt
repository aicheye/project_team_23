package com.campusyap.data.repository

import com.campusyap.data.api.CampusYapApiService
import com.campusyap.data.model.PostDto
import com.campusyap.data.model.PostsResponse
import com.campusyap.data.preferences.PreferencesManager
import com.campusyap.ui.feed.Post
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.*
import okhttp3.ResponseBody.Companion.toResponseBody
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.mockito.kotlin.mock
import org.mockito.kotlin.whenever
import retrofit2.Response

@OptIn(ExperimentalCoroutinesApi::class)
class PostRepositoryExtraTest {

    private val apiService: CampusYapApiService = mock()
    private val preferencesManager: PreferencesManager = mock()
    private lateinit var repo: PostRepository

    @Before
    fun setup() {
        repo = PostRepository(apiService, preferencesManager)
    }

    @Test
    fun `getPosts returns failure when response not successful`() = runTest {
        whenever(preferencesManager.getOrCreateDeviceId()).thenReturn("device-1")
        whenever(apiService.getPosts("Bearer device-1", 0.0, 0.0)).thenReturn(Response.error(500, "err".toResponseBody()))

        val res = repo.getPosts(0.0, 0.0)
        assertTrue(res.isFailure)
        assertEquals("HTTP 500", res.exceptionOrNull()?.message)
    }

    @Test
    fun `getPosts returns failure when body is null`() = runTest {
        whenever(preferencesManager.getOrCreateDeviceId()).thenReturn("device-1")
        whenever(apiService.getPosts("Bearer device-1", 0.0, 0.0)).thenReturn(Response.success<PostsResponse?>(null))

        val res = repo.getPosts(0.0, 0.0)
        assertTrue(res.isFailure)
        assertEquals("Empty response", res.exceptionOrNull()?.message)
    }

    @Test
    fun `getPosts returns failure when api throws exception`() = runTest {
        whenever(preferencesManager.getOrCreateDeviceId()).thenReturn("device-1")
        whenever(apiService.getPosts("Bearer device-1", 0.0, 0.0)).thenAnswer { throw RuntimeException("boom") }

        val res = repo.getPosts(0.0, 0.0)
        assertTrue(res.isFailure)
        assertEquals("boom", res.exceptionOrNull()?.message)
    }

    @Test
    fun `getPosts maps posts and handles malformed date`() = runTest {
        whenever(preferencesManager.getOrCreateDeviceId()).thenReturn("device-1")

        val dto = PostDto(id = "1", content = "hi", created_at = "not-a-date", reply_count = 0, score = 0)
        val postsResponse = PostsResponse(posts = listOf(dto))
        whenever(apiService.getPosts("Bearer device-1", 0.0, 0.0)).thenReturn(Response.success(postsResponse))

        val res = repo.getPosts(0.0, 0.0)
        assertTrue(res.isSuccess)
        val list = res.getOrNull()
        assertNotNull(list)
        assertEquals(1, list!!.size)
        val post = list[0]
        assertEquals("1", post.id)
        assertEquals("hi", post.content)
        assertEquals(0, post.replyCount)
        assertEquals(0, post.score)
        // malformed date should result in "unknown" timeAgo
        assertEquals("unknown", post.timeAgo)
    }
}

