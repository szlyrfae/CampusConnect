package my.edu.umt.campusconnect.partB

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.ServiceConnection
import android.os.Bundle
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.Message
import android.os.Messenger
import android.os.Process
import android.os.RemoteException
import android.os.SystemClock
import android.util.Log
import androidx.appcompat.app.AppCompatActivity
import androidx.core.os.bundleOf
import my.edu.umt.campusconnect.databinding.ActivityMessengerClientBinding

class MessengerClientActivity : AppCompatActivity() {
    private lateinit var binding: ActivityMessengerClientBinding
    private var serviceMessenger: Messenger? = null
    private var bound = false
    private var pending = 0
    private var startedAt = 0L

    private val clientMessenger = Messenger(object : Handler(Looper.getMainLooper()) {
        override fun handleMessage(msg: Message) {
            if (msg.what != MessengerService.MSG_REPLY) return
            if (pending > 0) {
                if (--pending == 0) binding.tvReply.text =
                    "1000 round trips: ${SystemClock.elapsedRealtime() - startedAt} ms"
            } else {
                binding.tvReply.text = "${msg.data.getString(MessengerService.KEY_TEXT)}\n" +
                    "service pid ${msg.data.getInt(MessengerService.KEY_PID)}, my pid ${Process.myPid()}"
            }
        }
    })

    private val connection = object : ServiceConnection {
        override fun onServiceConnected(name: ComponentName, binder: IBinder) {
            serviceMessenger = Messenger(binder)
            bound = true
            Log.d("LAB", "binder class = ${binder.javaClass.name}")
            binding.tvStatus.text = "Connected"
        }

        override fun onServiceDisconnected(name: ComponentName) {
            serviceMessenger = null
            bound = false
            binding.tvStatus.text = "Disconnected"
        }
    }

    private fun send(text: String) {
        val messenger = serviceMessenger
        if (messenger == null) {
            binding.tvStatus.text = "Service is not connected"
            return
        }
        val message = Message.obtain(null, MessengerService.MSG_HELLO).apply {
            data = bundleOf(MessengerService.KEY_TEXT to text)
            replyTo = clientMessenger
        }
        try {
            messenger.send(message)
        } catch (e: RemoteException) {
            binding.tvStatus.text = "Send failed"
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMessengerClientBinding.inflate(layoutInflater)
        setContentView(binding.root)
        binding.btnSend.setOnClickListener { send(binding.etText.text.toString()) }
        binding.btnBench.setOnClickListener {
            if (!bound) {
                binding.tvStatus.text = "Wait for service connection"
                return@setOnClickListener
            }
            pending = 1000
            startedAt = SystemClock.elapsedRealtime()
            repeat(1000) { send("ping $it") }
        }
    }

    override fun onStart() {
        super.onStart()
        bound = bindService(Intent(this, MessengerService::class.java), connection, Context.BIND_AUTO_CREATE)
    }

    override fun onStop() {
        if (bound) unbindService(connection)
        bound = false
        serviceMessenger = null
        pending = 0
        super.onStop()
    }
}
