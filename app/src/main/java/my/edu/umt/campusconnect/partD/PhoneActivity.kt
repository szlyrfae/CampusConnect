package my.edu.umt.campusconnect.partD

import android.Manifest
import android.annotation.SuppressLint
import android.app.AlertDialog
import android.content.ActivityNotFoundException
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import my.edu.umt.campusconnect.databinding.ActivityPhoneBinding

class PhoneActivity : AppCompatActivity() {
    private lateinit var binding: ActivityPhoneBinding
    private var pendingNumber: String? = null

    private val askCall = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val number = pendingNumber ?: return@registerForActivityResult
        if (granted) placeCall(number) else {
            binding.tvStatus.text = "Permission denied. Opening the dialer instead."
            openDialer(number)
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityPhoneBinding.inflate(layoutInflater)
        setContentView(binding.root)
        if (!packageManager.hasSystemFeature(PackageManager.FEATURE_TELEPHONY)) {
            binding.tvStatus.text = "This device has no telephony hardware; the dialer may be unavailable."
        }
        binding.btnDial.setOnClickListener { validNumber()?.let(::openDialer) }
        binding.btnCall.setOnClickListener {
            val number = validNumber() ?: return@setOnClickListener
            pendingNumber = number
            when {
                ContextCompat.checkSelfPermission(this, Manifest.permission.CALL_PHONE) == PackageManager.PERMISSION_GRANTED -> placeCall(number)
                shouldShowRequestPermissionRationale(Manifest.permission.CALL_PHONE) -> AlertDialog.Builder(this)
                    .setTitle("Why we need this")
                    .setMessage("Calling directly skips the dialer's confirmation. You can use Dial instead.")
                    .setPositiveButton("Continue") { _, _ -> askCall.launch(Manifest.permission.CALL_PHONE) }
                    .setNegativeButton("Use Dial") { _, _ -> openDialer(number) }
                    .show()
                else -> askCall.launch(Manifest.permission.CALL_PHONE)
            }
        }
    }

    private fun validNumber(): String? {
        val cleaned = binding.etNumber.text.toString().filterNot { it.isWhitespace() || it == '-' || it == '(' || it == ')' }
        return if (cleaned.matches(Regex("^\\+?[0-9]{7,15}$"))) cleaned else {
            binding.etNumber.error = "Enter a valid number, e.g. +60123456789"
            null
        }
    }

    private fun openDialer(number: String) = openSafely(Intent(Intent.ACTION_DIAL, Uri.fromParts("tel", number, null)))

    @SuppressLint("MissingPermission")
    private fun placeCall(number: String) {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CALL_PHONE) != PackageManager.PERMISSION_GRANTED) {
            binding.tvStatus.text = "Call permission is not granted. Use Dial instead."
            openDialer(number)
            return
        }
        openSafely(Intent(Intent.ACTION_CALL, Uri.fromParts("tel", number, null)))
    }

    private fun openSafely(intent: Intent) {
        try {
            startActivity(intent)
        } catch (_: ActivityNotFoundException) {
            binding.tvStatus.text = "No phone app can handle this action."
        } catch (_: SecurityException) {
            binding.tvStatus.text = "Call permission is unavailable. Use Dial instead."
        }
    }
}
