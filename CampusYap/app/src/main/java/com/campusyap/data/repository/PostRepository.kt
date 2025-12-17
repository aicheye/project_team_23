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

    suspend fun getPosts(lat: Double?, lon: Double?, sort: String? = null): Result<List<Post>> {
        Log.d("PostRepository", "Fetching posts…")

        return withContext(Dispatchers.IO) {
            try {
                val deviceId = preferencesManager.getOrCreateDeviceId()
                val authHeader = "Bearer $deviceId"

                // Detailed debug logs to help diagnose 401 / crash
                Log.d("PostRepository", "Using deviceId=$deviceId")
                Log.d("PostRepository", "Authorization header=$authHeader")

                val response = apiService.getPosts(authHeader, lat, lon, sort)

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
    suspend fun vote(postId: String, voteType: String): Result<Unit> {
        Log.d("PostRepository", "Voting: postId=$postId voteType=$voteType")

        return withContext(Dispatchers.IO) {
            try {
                val deviceId = preferencesManager.getOrCreateDeviceId()
                val authHeader = "Bearer $deviceId"

                // Convert vote type: "up" = true, "down" = false, "none" = null (remove vote)
                val voteBoolean: Boolean? = when (voteType.lowercase()) {
                    "up" -> true
                    "down" -> false
                    else -> null  // "none" or any other value removes the vote
                }
                val response = apiService.vote(
                    authHeader = authHeader,
                    id = postId,
                    body = com.campusyap.data.api.VoteRequest(vote_type = voteBoolean)
                )

                if (!response.isSuccessful) {
                    val code = response.code()
                    val errorBody = try { response.errorBody()?.string() } catch (_: Exception) { "<unable to read>" }
                    Log.d("PostRepository", "Vote failed: $code; errorBody=$errorBody")
                    return@withContext Result.failure(Exception("HTTP $code"))
                }

                Result.success(Unit)
            } catch (e: Exception) {
                Log.e("PostRepository", "Vote request failed", e)
                Result.failure(e)
            }
        }
    }

}
