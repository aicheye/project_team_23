package com.campusyap.data.repository

import com.campusyap.data.api.CampusYapApiService
import com.campusyap.data.model.ConfirmResponse
import com.campusyap.data.model.VerifyRequest
import com.campusyap.data.model.VerifyResponse
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.*
import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Test
import org.mockito.kotlin.mock
import org.mockito.kotlin.whenever
import retrofit2.Response

@OptIn(ExperimentalCoroutinesApi::class)
class VerificationRepositoryTest {

    private val apiService: CampusYapApiService = mock()
    private lateinit var repo: VerificationRepository

    @Before
    fun setup() {
        repo = VerificationRepository(apiService)
    }

    @Test
    fun `requestVerification forwards verify request and returns response`() = runTest {
        whenever(apiService.requestVerification(VerifyRequest("a@uwaterloo.ca", "device")))
            .thenReturn(Response.success(VerifyResponse("ok")))

        val resp = repo.requestVerification("a@uwaterloo.ca", "device")
        assertEquals(200, resp.code())
        assertEquals("ok", resp.body()?.message)
    }

    @Test
    fun `confirmVerification forwards token and returns response`() = runTest {
        whenever(apiService.confirmVerification("123456")).thenReturn(Response.success(ConfirmResponse("ok", "a@uwaterloo.ca", true)))

        val resp = repo.confirmVerification("123456")
        assertEquals(200, resp.code())
        assertEquals(true, resp.body()?.verified)
    }

    @Test
    fun `checkVerificationStatus forwards device id and returns response`() = runTest {
        whenever(apiService.checkVerificationStatus("device-1")).thenReturn(Response.success(ConfirmResponse("ok", "a@uwaterloo.ca", false)))

        val resp = repo.checkVerificationStatus("device-1")
        assertEquals(200, resp.code())
        assertEquals(false, resp.body()?.verified)
    }
}

