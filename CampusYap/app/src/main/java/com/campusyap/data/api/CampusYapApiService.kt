package com.campusyap.data.api

import com.campusyap.data.model.ConfirmResponse
import com.campusyap.data.model.VerifyRequest
import com.campusyap.data.model.VerifyResponse
import com.campusyap.data.model.PostsResponse
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query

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

    // New: fetch posts near the given coordinates
    @GET("/api/posts")
    suspend fun getPosts(
        @Header("Authorization") authorization: String,
        @Query("lat") lat: Double?,
        @Query("lon") lon: Double?
    ): Response<PostsResponse>
}
