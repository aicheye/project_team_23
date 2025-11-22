package com.example.campusyap.ui.vote

class VoteController {

    /**
     * Computes the new score + vote state based on the user’s action.
     */
    fun applyVote(currentScore: Int, currentVote: Int, newVote: Int): Pair<Int, Int> {

        // If user taps the same vote → remove vote
        if (currentVote == newVote) {
            return Pair(
                currentScore - newVote,  // remove +1 or -1
                0                         // reset vote to neutral
            )
        }

        // If switching: up → down or down → up
        val scoreChange = when {
            currentVote == 1 && newVote == -1 -> -2   // from +1 to -1
            currentVote == -1 && newVote == 1 -> 2    // from -1 to +1
            else -> newVote                          // neutral → vote
        }

        return Pair(currentScore + scoreChange, newVote)
    }
}
