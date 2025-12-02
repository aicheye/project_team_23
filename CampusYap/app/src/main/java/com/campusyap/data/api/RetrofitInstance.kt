package com.campusyap.data.api

import android.util.Log
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

object RetrofitInstance {
    private val loggingInterceptor = HttpLoggingInterceptor().apply {
        level = HttpLoggingInterceptor.Level.BODY
    }

    private val okHttpClient = OkHttpClient.Builder()
        .addInterceptor(loggingInterceptor)
        .addInterceptor { chain ->
            try {
                chain.proceed(chain.request())
            } catch (e: Exception) {
                Log.e("RetrofitInstance", "Network error: ${e.message}", e)
                throw e
            }
        }
        .connectTimeout(10, TimeUnit.SECONDS)
        .readTimeout(10, TimeUnit.SECONDS)
        .writeTimeout(10, TimeUnit.SECONDS)
        .retryOnConnectionFailure(true)
        .build()

    // Default base URL used in normal runs. Tests can override via `setBaseUrl`.
    @Volatile
    private var baseUrl: String = "http://10.0.2.2:5000/"

    @Volatile
    private var retrofit: Retrofit = buildRetrofit(baseUrl)

    @Volatile
    private var apiService: CampusYapApiService = retrofit.create(CampusYapApiService::class.java)

    private fun buildRetrofit(url: String): Retrofit {
        // Diagnostic log to confirm which base URL is being used when building Retrofit
        Log.d("RetrofitInstance", "buildRetrofit - baseUrl=$url")
        return Retrofit.Builder()
            .baseUrl(url)
            .client(okHttpClient)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
    }

    /**
     * Replace the base URL at runtime and rebuild Retrofit + API service.
     * Intended for tests (instrumentation) to point to MockWebServer.
     */
    @Synchronized
    fun setBaseUrl(url: String) {
        if (!url.endsWith("/")) {
            baseUrl = url + "/"
        } else {
            baseUrl = url
        }
        Log.d("RetrofitInstance", "setBaseUrl -> $baseUrl")
        retrofit = buildRetrofit(baseUrl)
        apiService = retrofit.create(CampusYapApiService::class.java)
        Log.d("RetrofitInstance", "Retrofit rebuilt; apiService recreated")
    }

    fun getBaseUrl(): String = baseUrl

    fun getRetrofit(): Retrofit = retrofit

    fun getApiService(): CampusYapApiService = apiService

    // Backwards-compatible lazy vals for callers expecting these names
    // (small wrappers to the mutable instances above)
    val retrofitInstance: Retrofit
        get() = getRetrofit()

    val api: CampusYapApiService
        get() = getApiService()
}
