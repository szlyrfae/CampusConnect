package my.edu.umt.campusconnect

import android.content.Intent
import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import com.google.android.material.button.MaterialButton
import my.edu.umt.campusconnect.databinding.ActivityMainBinding

data class Lab(val code: String, val title: String, val slide: String, val target: Class<*>)

class MainActivity : AppCompatActivity() {
    private lateinit var binding: ActivityMainBinding

    private val labs = listOf(
        Lab("A1", "Explicit Intent", "5.2", my.edu.umt.campusconnect.partA.ExplicitSenderActivity::class.java),
        Lab("A2", "Implicit Intent", "5.2", my.edu.umt.campusconnect.partA.ImplicitActivity::class.java),
        Lab("A3", "Parcelable and size limit", "5.3", my.edu.umt.campusconnect.partA.ParcelSenderActivity::class.java),
        Lab("A4", "Activity Result API", "5.4", my.edu.umt.campusconnect.partA.ResultApiActivity::class.java),
        Lab("A5", "Fragments and ViewModel", "5.5", my.edu.umt.campusconnect.partA.FragmentLabActivity::class.java),
        Lab("A6", "Broadcast", "5.6", my.edu.umt.campusconnect.partA.BroadcastActivity::class.java),
        Lab("B1", "Bound Service", "5.8", my.edu.umt.campusconnect.partB.BoundServiceActivity::class.java),
        Lab("B2", "Messenger IPC", "5.9", my.edu.umt.campusconnect.partB.MessengerClientActivity::class.java),
        Lab("C1", "REST with Retrofit", "5.10", my.edu.umt.campusconnect.partC.RetrofitActivity::class.java),
        Lab("C2", "WebSocket", "5.11", my.edu.umt.campusconnect.partC.WebSocketActivity::class.java),
        Lab("C3", "Short-range radios", "5.12-5.13", my.edu.umt.campusconnect.partC.ShortRangeActivity::class.java),
        Lab("D1", "Phone calls", "5.14", my.edu.umt.campusconnect.partD.PhoneActivity::class.java),
        Lab("D2", "SMS", "5.15", my.edu.umt.campusconnect.partD.SmsActivity::class.java),
        Lab("E1", "Toast and Snackbar", "5.16", my.edu.umt.campusconnect.partE.ToastSnackbarActivity::class.java),
        Lab("E2", "Dialogs", "5.17", my.edu.umt.campusconnect.partE.DialogActivity::class.java),
        Lab("E3", "Notification", "5.18", my.edu.umt.campusconnect.partE.NotificationActivity::class.java)
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        title = "CampusConnect Labs"

        labs.forEach { lab ->
            val button = MaterialButton(this).apply {
                text = "${lab.code}  ${lab.title}  (slide ${lab.slide})"
                isAllCaps = false
                setOnClickListener {
                    startActivity(Intent(this@MainActivity, lab.target))
                }
            }
            binding.labList.addView(button)
        }
    }
}
