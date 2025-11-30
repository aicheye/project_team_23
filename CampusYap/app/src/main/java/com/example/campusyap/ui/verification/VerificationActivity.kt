package com.example.campusyap.ui.verification

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.example.campusyap.MainActivity
import com.example.campusyap.data.api.RetrofitInstance
import com.example.campusyap.data.preferences.PreferencesManager
import com.example.campusyap.data.repository.VerificationRepository
import com.example.campusyap.ui.theme.CampusYapTheme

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

