package com.example.campusyap.network

import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.POST
import retrofit2.http.Path

data class VoteRequest(
    val vote_type: Int
)

interface VoteApi {

    @POST("api/vote/{postId}")
    suspend fun sendVote(
        @Path("postId") postId: Int,
        @Body body: VoteRequest
    ): Response<Unit>
}
