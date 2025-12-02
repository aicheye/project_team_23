package com.campusyap.data.repository

import android.util.Log
import com.campusyap.data.api.CampusYapApiService
import com.campusyap.data.model.PostDto
import com.campusyap.ui.feed.Post
import com.campusyap.utils.formatRelativeTime
import com.campusyap.data.preferences.PreferencesManager
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class PostRepository(
    private val apiService: CampusYapApiService,
    private val preferencesManager: PreferencesManager
) {

    suspend fun getPosts(lat: Double, lon: Double): Result<List<Post>> {
        Log.d("PostRepository", "Fetching posts…")

        return withContext(Dispatchers.IO) {
            try {
                val deviceId = preferencesManager.getOrCreateDeviceId()
                val authHeader = "Bearer $deviceId"

                // Detailed debug logs to help diagnose 401 / crash
                Log.d("PostRepository", "Using deviceId=$deviceId")
                Log.d("PostRepository", "Authorization header=$authHeader")

                // Use the RetrofitInstance.api at call-time so tests that swap the base URL
                // (via RetrofitInstance.setBaseUrl) are respected even if repositories/viewmodels
                // were constructed earlier.
                val response = com.campusyap.data.api.RetrofitInstance.api.getPosts(authHeader, lat, lon)

                if (!response.isSuccessful) {
                    val code = response.code()
                    val errorBody = try { response.errorBody()?.string() } catch (_: Exception) { "<unable to read>" }
                    Log.d("PostRepository", "Response not successful: $code; errorBody=$errorBody")
                    return@withContext Result.failure(Exception("HTTP $code"))
                }

                val body = response.body()
                if (body == null) {
                    Log.d("PostRepository", "Response body is null")
                    return@withContext Result.failure(Exception("Empty response"))
                }

                val posts = body.posts.map { dto: PostDto ->
                    Post(
                        id = dto.id,
                        content = dto.content,
                        timeAgo = formatRelativeTime(dto.created_at),
                        replyCount = dto.reply_count,
                        score = dto.score
                    )
                }

                Result.success(posts)

            } catch (e: Exception) {
                Log.e("PostRepository", "Failed to fetch posts", e)
                Result.failure(e)
            }
        }
    }
}