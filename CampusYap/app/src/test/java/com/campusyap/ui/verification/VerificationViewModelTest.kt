package com.campusyap.ui.verification

import com.campusyap.data.model.ConfirmResponse
import com.campusyap.data.model.VerifyResponse
import com.campusyap.data.repository.VerificationRepository
import com.campusyap.data.preferences.PreferencesManager
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.*
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.ResponseBody.Companion.toResponseBody
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.mockito.kotlin.mock
import org.mockito.kotlin.whenever
import retrofit2.Response

@OptIn(ExperimentalCoroutinesApi::class)
class VerificationViewModelTest {

    private val repository: VerificationRepository = mock()
    private val preferencesManager: PreferencesManager = mock()

    private val testDispatcher = UnconfinedTestDispatcher()
    private val testScope = TestScope(testDispatcher)

    @Before
    fun setup() {
        Dispatchers.setMain(testDispatcher)
    }

    @After
    fun tearDown() {
        Dispatchers.resetMain()
    }

    @Test
    fun `sendVerificationCode with invalid email sets error state immediately`() = testScope.runTest {
        val vm = VerificationViewModel(repository, preferencesManager)

        vm.sendVerificationCode("foo@gmail.com")

        val state = vm.uiState.value
        assertTrue(state is VerificationUiState.Error)
        assertEquals("Please enter a valid @uwaterloo.ca or @mylaurier.ca email", (state as VerificationUiState.Error).message)
    }

    @Test
    fun `sendVerificationCode with valid email and successful response moves to TokenEntry and stores email`() = testScope.runTest {
        whenever(preferencesManager.getOrCreateDeviceId()).thenReturn("device-1")
        whenever(repository.requestVerification("student@uwaterloo.ca", "device-1"))
            .thenReturn(Response.success(VerifyResponse("sent")))

        val vm = VerificationViewModel(repository, preferencesManager)

        vm.sendVerificationCode("student@uwaterloo.ca")
        // allow coroutine to complete
        advanceUntilIdle()

        val state = vm.uiState.value
        assertTrue(state is VerificationUiState.TokenEntry)
        assertEquals("student@uwaterloo.ca", (state as VerificationUiState.TokenEntry).email)
    }

    @Test
    fun `sendVerificationCode with API error parses error body into Error state`() = testScope.runTest {
        whenever(preferencesManager.getOrCreateDeviceId()).thenReturn("device-1")

        val errorJson = "{\"error\":\"already registered\"}"
        val responseBody = errorJson.toResponseBody("application/json".toMediaTypeOrNull())
        whenever(repository.requestVerification("student@uwaterloo.ca", "device-1"))
            .thenReturn(Response.error(400, responseBody))

        val vm = VerificationViewModel(repository, preferencesManager)

        vm.sendVerificationCode("student@uwaterloo.ca")
        advanceUntilIdle()

        val state = vm.uiState.value
        assertTrue(state is VerificationUiState.Error)
        assertEquals("already registered", (state as VerificationUiState.Error).message)
    }

    @Test
    fun `verifyToken with malformed token sets error`() = testScope.runTest {
        val vm = VerificationViewModel(repository, preferencesManager)

        vm.verifyToken("12ab")

        val state = vm.uiState.value
        assertTrue(state is VerificationUiState.Error)
        assertEquals("Please enter a valid 6-digit code", (state as VerificationUiState.Error).message)
    }

    @Test
    fun `verifyToken with API error produces parsed error message`() = testScope.runTest {
        val errorJson = "{\"error\":\"Invalid code\"}"
        val responseBody = errorJson.toResponseBody("application/json".toMediaTypeOrNull())

        whenever(repository.confirmVerification("123456")).thenReturn(Response.error(400, responseBody))

        val vm = VerificationViewModel(repository, preferencesManager)

        vm.verifyToken("123456")
        advanceUntilIdle()

        val state = vm.uiState.value
        assertTrue(state is VerificationUiState.Error)
        assertEquals("Invalid code", (state as VerificationUiState.Error).message)
    }
}

