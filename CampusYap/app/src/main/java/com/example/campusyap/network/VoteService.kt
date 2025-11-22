package com.example.campusyap.network

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

object VoteService {

    private const val BASE_URL = "http://10.0.2.2:5000/"

    val api: VoteApi by lazy {
        Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(VoteApi::class.java)
    }
}
