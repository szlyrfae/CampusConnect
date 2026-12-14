package my.edu.umt.campusconnect.partE

import android.Manifest
import android.annotation.SuppressLint
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.ActivityNotFoundException
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import com.google.android.material.snackbar.Snackbar
import my.edu.umt.campusconnect.databinding.ActivityNotificationBinding

class NotificationActivity : AppCompatActivity() {
    companion object {
        const val CH_UPDATES = "updates"
        const val CH_URGENT = "urgent"
    }

    private lateinit var binding: ActivityNotificationBinding
    private var pendingChannel = CH_UPDATES
    private var nextId = 1

    private val askPost = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) send(pendingChannel) else showPermissionMessage()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityNotificationBinding.inflate(layoutInflater)
        setContentView(binding.root)
        createChannels()
        binding.btnDefault.setOnClickListener { notifyOn(CH_UPDATES) }
        binding.btnUrgent.setOnClickListener { notifyOn(CH_URGENT) }
    }

    private fun createChannels() {
        val manager = getSystemService(NotificationManager::class.java)
        manager.createNotificationChannel(
            NotificationChannel(CH_UPDATES, "Course updates", NotificationManager.IMPORTANCE_DEFAULT)
                .apply { description = "Lab and class announcements" }
        )
        manager.createNotificationChannel(
            NotificationChannel(CH_URGENT, "Urgent alerts", NotificationManager.IMPORTANCE_HIGH)
                .apply { description = "Exam and deadline changes" }
        )
    }

    private fun notifyOn(channelId: String) {
        pendingChannel = channelId
        val needsPermission = Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
        if (needsPermission) askPost.launch(Manifest.permission.POST_NOTIFICATIONS) else send(channelId)
    }

    private fun showPermissionMessage() {
        Snackbar.make(binding.root, "Notifications are off for this app.", Snackbar.LENGTH_LONG)
            .setAction("Settings") { openNotificationSettings() }
            .show()
    }

    @SuppressLint("MissingPermission")
    private fun send(channelId: String) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            showPermissionMessage()
            return
        }
        val id = nextId++
        val open = Intent(this, NotificationTargetActivity::class.java)
            .putExtra(NotificationTargetActivity.EXTRA_MSG, "Opened from channel: $channelId")
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        val pending = PendingIntent.getActivity(
            this, id, open, PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        val notification = NotificationCompat.Builder(this, channelId)
            .setSmallIcon(android.R.drawable.stat_notify_chat)
            .setContentTitle("CampusConnect")
            .setContentText("Lab 6 is open. Tap to continue.")
            .setContentIntent(pending)
            .setAutoCancel(true)
            .build()
        NotificationManagerCompat.from(this).notify(id, notification)
        binding.tvStatus.text = "Posted notification on channel: $channelId"
    }

    private fun openNotificationSettings() {
        try {
            startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, packageName))
        } catch (_: ActivityNotFoundException) {
            binding.tvStatus.text = "Open CampusConnect notification settings from system settings."
        }
    }
}
