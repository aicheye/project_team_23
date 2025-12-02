package com.example.campusyap.data.repository

import android.util.Log
import com.example.campusyap.data.api.CampusYapApiService
import com.example.campusyap.data.model.PostDto
import com.example.campusyap.ui.feed.Post
import com.example.campusyap.utils.formatRelativeTime
import com.example.campusyap.data.preferences.PreferencesManager
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class PostRepository(
    private val apiService: CampusYapApiService,
    private val preferencesManager: PreferencesManager
) {

    suspend fun getPosts(lat: Double?, lon: Double?): Result<List<Post>> {
        Log.d("PostRepository", "Fetching posts…")

        return withContext(Dispatchers.IO) {
            try {
                val deviceId = preferencesManager.getOrCreateDeviceId()
                val authHeader = "Bearer $deviceId"

                // Detailed debug logs to help diagnose 401 / crash
                Log.d("PostRepository", "Using deviceId=$deviceId")
                Log.d("PostRepository", "Authorization header=$authHeader")

                val response = apiService.getPosts(authHeader, lat, lon)

                if (!response.isSuccessful) {
                    val code = response.code()
                    val errorBody = try { response.errorBody()?.string() } catch (e: Exception) { "<unable to read>" }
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