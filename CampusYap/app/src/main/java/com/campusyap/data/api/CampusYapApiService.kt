package com.campusyap.data.api

import com.campusyap.data.model.ConfirmResponse
import com.campusyap.data.model.VerifyRequest
import com.campusyap.data.model.VerifyResponse
import com.campusyap.data.model.PostsResponse
import com.campusyap.data.model.PostResponse
import com.campusyap.data.model.RepliesResponse
import com.campusyap.data.model.CreatePostRequest
import com.campusyap.data.model.CreatePostResponse
import com.campusyap.data.model.ReplyRequest // <--- Make sure this is imported
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query

data class VoteRequest(val vote_type: Boolean?)  // null = remove vote


interface CampusYapApiService {

    @POST("/api/verify")
    suspend fun requestVerification(
        @Body request: VerifyRequest
    ): Response<VerifyResponse>

    @GET("/api/confirm/{token}")
    suspend fun confirmVerification(
        @Path("token") token: String
    ): Response<ConfirmResponse>

    @GET("/api/verify/{deviceId}")
    suspend fun checkVerificationStatus(
        @Path("deviceId") deviceId: String
    ): Response<ConfirmResponse>

    @GET("/api/posts")
    suspend fun getPosts(
        @Header("Authorization") authorization: String,
        @Query("lat") lat: Double?,
        @Query("lon") lon: Double?,
        @Query("sort") sort: String? = null
    ): Response<PostsResponse>

    @GET("/api/post/{post_id}")
    suspend fun getPost(
        @Path("post_id") postId: String,
        @Header("Authorization") authorization: String
    ): Response<PostResponse>

    @GET("/api/replies/{post_id}")
    suspend fun getReplies(
        @Path("post_id") postId: String,
        @Header("Authorization") authorization: String
    ): Response<RepliesResponse>

    @POST("/api/post")
    suspend fun createPost(
        @Header("Authorization") authorization: String,
        @Body request: CreatePostRequest
    ): Response<CreatePostResponse>

    // --- ADD THIS FUNCTION ---
    @POST("/api/reply/{post_id}")
    suspend fun postReply(
        @Path("post_id") postId: String,
        @Header("Authorization") authorization: String,
        @Body request: ReplyRequest
    ): Response<Unit>
    // We use Response<Unit> because the app currently ignores the response body
    // on success, but checks the HTTP 201 status code.

    @POST("/api/vote/{id}")
    suspend fun vote(
        @Header("Authorization") authHeader: String,
        @Path("id") id: String,
        @Body body: VoteRequest
    ): Response<Unit>

}
