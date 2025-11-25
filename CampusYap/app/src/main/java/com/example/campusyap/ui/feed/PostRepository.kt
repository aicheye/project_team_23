package com.example.campusyap.ui.feed

import android.util.Log
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

import android.text.format.DateUtils
import java.time.OffsetDateTime
import com.example.campusyap.utils.formatRelativeTime

fun formatTimeAgo(isoString: String): String {
    return try {
        val time = OffsetDateTime.parse(isoString).toInstant().toEpochMilli()
        val now = System.currentTimeMillis()

        DateUtils.getRelativeTimeSpanString(
            time,
            now,
            DateUtils.MINUTE_IN_MILLIS,
            DateUtils.FORMAT_ABBREV_RELATIVE
        ).toString()

    } catch (e: Exception) {
        "unknown"
    }
}

class PostRepository(private val baseUrl: String = "http://10.36.113.34:5000") {

    suspend fun getPosts(lat: Double, lon: Double): Result<List<Post>> {
        Log.d("PostRepository", "Fetching posts…")

        return withContext(Dispatchers.IO) {
            try {
                val url = URL("$baseUrl/api/posts?lat=$lat&lon=$lon")
                val connection = url.openConnection() as HttpURLConnection
                connection.requestMethod = "GET"
                connection.connectTimeout = 5000
                connection.readTimeout = 5000

                val responseCode = connection.responseCode
                Log.d("PostRepository", "Response code: $responseCode")

                if (responseCode != HttpURLConnection.HTTP_OK) {
                    return@withContext Result.failure(Exception("HTTP $responseCode"))
                }

                val response = connection.inputStream.bufferedReader().readText()
                Log.d("PostRepository", "Raw response: $response")

                val root = JSONObject(response)

                // Extract "posts"
                val postsJson = root.getJSONArray("posts")
                val posts = mutableListOf<Post>()

                for (i in 0 until postsJson.length()) {
                    val obj = postsJson.getJSONObject(i)

                    posts.add(
                        Post(
                            id = obj.getString("id"), // ID is a UUID string
                            content = obj.getString("content"),
                            timeAgo = formatRelativeTime(obj.getString("created_at")),
                            replyCount = obj.getInt("reply_count"),
                            score = obj.getInt("score")
                        )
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
