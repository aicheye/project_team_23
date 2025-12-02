package com.campusyap.ui.verification

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.campusyap.MainActivity
import com.campusyap.data.api.RetrofitInstance
import com.campusyap.data.preferences.PreferencesManager
import com.campusyap.data.repository.VerificationRepository
import com.campusyap.ui.theme.CampusYapTheme

class VerificationActivity : ComponentActivity() {

    private lateinit var viewModel: VerificationViewModel

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        // Initialize dependencies
        val preferencesManager = PreferencesManager(applicationContext)
        val repository = VerificationRepository(RetrofitInstance.apiService)
        viewModel = VerificationViewModel(repository, preferencesManager)

        setContent {
            CampusYapTheme {
                VerificationFlow(
                    viewModel = viewModel,
                    onVerificationComplete = {
                        // Navigate to main activity
                        val intent = Intent(this@VerificationActivity, MainActivity::class.java)
                        startActivity(intent)
                        finish()
                    }
                )
            }
        }
    }
}

