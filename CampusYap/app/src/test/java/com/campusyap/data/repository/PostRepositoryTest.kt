package com.campusyap.data.repository

import com.campusyap.data.api.CampusYapApiService
import com.campusyap.data.model.PostDto
import com.campusyap.data.model.PostsResponse
import com.campusyap.data.preferences.PreferencesManager
import kotlinx.coroutines.runBlocking
import okhttp3.ResponseBody.Companion.toResponseBody
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.mockito.Mock
import org.mockito.Mockito.`when`
import org.mockito.MockitoAnnotations
import retrofit2.Response

class PostRepositoryTest {

    @Mock
    private lateinit var apiService: CampusYapApiService

    @Mock
    private lateinit var preferencesManager: PreferencesManager

    private lateinit var repository: PostRepository

    @Before
    fun setup() {
        MockitoAnnotations.openMocks(this)
        repository = PostRepository(apiService, preferencesManager)
    }

    @Test
    fun `getPosts returns success when api call is successful`() = runBlocking {
        // Arrange
        val lat = 43.4723
        val lon = -80.5449
        val deviceId = "test_device_id"
        val authHeader = "Bearer $deviceId"
        val mockPosts = listOf(
            // PostDto(id: String, content: String, created_at: String, reply_count: Int, score: Int)
            PostDto("1", "Content 1", "2023-10-01T12:00:00Z", 10, 2),
            PostDto("2", "Content 2", "2023-10-01T13:00:00Z", 5, 0)
        )
        val mockResponse = PostsResponse(mockPosts)

        `when`(preferencesManager.getOrCreateDeviceId()).thenReturn(deviceId)
        `when`(apiService.getPosts(authHeader, lat, lon)).thenReturn(Response.success(mockResponse))

        // Act
        val result = repository.getPosts(lat, lon)

        // Assert
        assertTrue(result.isSuccess)
        assertEquals(2, result.getOrNull()?.size)
        assertEquals("Content 1", result.getOrNull()?.get(0)?.content)
    }

    @Test
    fun `getPosts returns failure when api call fails`() = runBlocking {
        // Arrange
        val lat = 43.4723
        val lon = -80.5449
        val deviceId = "test_device_id"
        val authHeader = "Bearer $deviceId"

        `when`(preferencesManager.getOrCreateDeviceId()).thenReturn(deviceId)
        `when`(apiService.getPosts(authHeader, lat, lon)).thenReturn(Response.error(500, "".toResponseBody()))

        // Act
        val result = repository.getPosts(lat, lon)

        // Assert
        assertTrue(result.isFailure)
        assertEquals("HTTP 500", result.exceptionOrNull()?.message)
    }
}
