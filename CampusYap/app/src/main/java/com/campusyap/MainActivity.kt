package com.campusyap

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountBox
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.Home
import androidx.compose.material3.*
import androidx.compose.material3.adaptive.navigationsuite.NavigationSuiteScaffold
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.LayoutDirection
import androidx.lifecycle.viewmodel.compose.viewModel
import com.campusyap.ui.feed.FeedScreen
import com.campusyap.ui.newpost.NewPostActivity
import com.campusyap.ui.theme.CampusYapTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            CampusYapTheme {
                CampusYapApp()
            }
        }
    }
}

@Composable
fun CampusYapApp() {
    var currentDestination by remember { mutableStateOf(AppDestinations.HOME) }
    val context = LocalContext.current

    NavigationSuiteScaffold(
        navigationSuiteItems = {
            AppDestinations.entries.forEach { destination ->
                item(
                    icon = { Icon(destination.icon, contentDescription = destination.label) },
                    label = { Text(destination.label) },
                    selected = destination == currentDestination,
                    onClick = { currentDestination = destination }
                )
            }
        }
    ) {
        Scaffold(modifier = Modifier.fillMaxSize()) { padding ->
            when (currentDestination) {
                AppDestinations.HOME -> FeedScreen(
                    modifier = Modifier.padding(padding),
                    onCreatePost = {
                        // Launch NewPostActivity
                        val intent = Intent(context, NewPostActivity::class.java)
                        context.startActivity(intent)
                    }
                )
                AppDestinations.FAVORITES -> Text(
                    text = "Favorites",
                    modifier = Modifier.padding(padding)
                )
                AppDestinations.PROFILE -> Text(
                    text = "Profile",
                    modifier = Modifier.padding(padding)
                )
            }
        }
    }
}



enum class AppDestinations(
    val label: String,
    val icon: ImageVector
) {
    HOME("Home", Icons.Default.Home),
    FAVORITES("Favorites", Icons.Default.Favorite),
    PROFILE("Profile", Icons.Default.AccountBox),
}
