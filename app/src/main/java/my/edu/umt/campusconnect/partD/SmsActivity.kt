package my.edu.umt.campusconnect.partD

import android.Manifest
import android.app.Activity
import android.app.PendingIntent
import android.content.ActivityNotFoundException
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.telephony.SmsManager
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import my.edu.umt.campusconnect.databinding.ActivitySmsBinding

class SmsActivity : AppCompatActivity() {
    companion object {
        const val ACTION_SMS_SENT = "my.edu.umt.campusconnect.SMS_SENT"
    }

    private lateinit var binding: ActivitySmsBinding
    private var partsLeft = 0
    private var receiverRegistered = false

    private val sentReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            if (partsLeft > 0) partsLeft--
            val result = if (resultCode == Activity.RESULT_OK) "Part sent" else "Failed (code $resultCode)"
            binding.tvStatus.text = "$result. Parts left: $partsLeft"
        }
    }

    private val askSms = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) sendDirect() else binding.tvStatus.text = "Permission denied. Use the SMS app option instead."
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivitySmsBinding.inflate(layoutInflater)
        setContentView(binding.root)

        binding.btnApp.setOnClickListener {
            val number = cleanNumber()
            val text = binding.etMessage.text.toString()
            if (number == null || text.isBlank()) {
                binding.tvStatus.text = "Enter a valid number and a message"
                return@setOnClickListener
            }
            val intent = Intent(Intent.ACTION_SENDTO, android.net.Uri.fromParts("smsto", number, null))
                .putExtra("sms_body", text)
            try {
                startActivity(intent)
            } catch (_: ActivityNotFoundException) {
                binding.tvStatus.text = "No SMS app found"
            }
        }

        binding.btnPreview.setOnClickListener {
            val message = binding.etMessage.text.toString()
            if (message.isBlank()) {
                binding.tvStatus.text = "Enter a message to count its parts"
            } else {
                val parts = smsManager().divideMessage(message)
                binding.tvStatus.text = "${message.length} characters = ${parts.size} SMS part(s)"
            }
        }

        binding.btnDirect.setOnClickListener {
            if (cleanNumber() == null || binding.etMessage.text.isBlank()) {
                binding.tvStatus.text = "Enter a valid number and a message"
                return@setOnClickListener
            }
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.SEND_SMS) == PackageManager.PERMISSION_GRANTED) {
                sendDirect()
            } else {
                askSms.launch(Manifest.permission.SEND_SMS)
            }
        }
    }

    private fun cleanNumber(): String? {
        val value = binding.etNumber.text.toString().filterNot(Char::isWhitespace).replace("-", "")
        return value.takeIf { it.matches(Regex("^\\+?[0-9]{7,15}$")) }
    }

    @Suppress("DEPRECATION")
    private fun smsManager(): SmsManager = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
        getSystemService(SmsManager::class.java)
    } else {
        SmsManager.getDefault()
    }

    @Suppress("MissingPermission")
    private fun sendDirect() {
        val number = cleanNumber()
        val text = binding.etMessage.text.toString()
        if (number == null || text.isBlank()) {
            binding.tvStatus.text = "Enter a valid number and a message"
            return
        }
        try {
            val manager = smsManager()
            val parts = manager.divideMessage(text)
            partsLeft = parts.size
            val sentIntents = ArrayList(parts.mapIndexed { index, _ ->
                PendingIntent.getBroadcast(
                    this,
                    index,
                    Intent(ACTION_SMS_SENT).setPackage(packageName),
                    PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
                )
            })
            manager.sendMultipartTextMessage(number, null, parts, sentIntents, null)
            binding.tvStatus.text = "Sending ${parts.size} part(s)..."
        } catch (e: SecurityException) {
            binding.tvStatus.text = "SMS permission is unavailable. Use the SMS app option instead."
        } catch (e: IllegalArgumentException) {
            binding.tvStatus.text = "This device could not send the message: ${e.message}"
        }
    }

    override fun onStart() {
        super.onStart()
        ContextCompat.registerReceiver(this, sentReceiver, IntentFilter(ACTION_SMS_SENT), ContextCompat.RECEIVER_NOT_EXPORTED)
        receiverRegistered = true
    }

    override fun onStop() {
        if (receiverRegistered) unregisterReceiver(sentReceiver)
        receiverRegistered = false
        super.onStop()
    }
}
