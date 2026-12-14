package my.edu.umt.campusconnect.partB

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.ServiceConnection
import android.os.Bundle
import android.os.IBinder
import android.os.Process
import android.util.Log
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import my.edu.umt.campusconnect.databinding.ActivityBoundServiceBinding

class BoundServiceActivity : AppCompatActivity() {
    private lateinit var binding: ActivityBoundServiceBinding
    private var service: CounterService? = null
    private var bound = false

    private val connection = object : ServiceConnection {
        override fun onServiceConnected(name: ComponentName, binder: IBinder) {
            service = (binder as? CounterService.LocalBinder)?.getService()
            bound = service != null
            Log.d("LAB", "binder class = ${binder.javaClass.name}")
            binding.tvStatus.text = service?.let { "Bound. service pid ${it.pid()}, my pid ${Process.myPid()}" }
                ?: "Could not connect"
        }

        override fun onServiceDisconnected(name: ComponentName) {
            service = null
            bound = false
            binding.tvStatus.text = "Disconnected"
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityBoundServiceBinding.inflate(layoutInflater)
        setContentView(binding.root)

        binding.btnNext.setOnClickListener {
            val current = service
            if (current != null) binding.tvNumber.text = "Number: ${current.nextNumber()}"
            else Toast.makeText(this, "Not bound yet", Toast.LENGTH_SHORT).show()
        }
        binding.btnStart.setOnClickListener { startService(Intent(this, CounterService::class.java)) }
        binding.btnStop.setOnClickListener { stopService(Intent(this, CounterService::class.java)) }
        binding.btnLoop.setOnClickListener {
            val current = service ?: return@setOnClickListener
            val start = System.nanoTime()
            repeat(1000) { current.nextNumber() }
            binding.tvNumber.text = "1000 local calls: ${(System.nanoTime() - start) / 1000} microseconds"
        }
    }

    override fun onStart() {
        super.onStart()
        bound = bindService(Intent(this, CounterService::class.java), connection, Context.BIND_AUTO_CREATE)
    }

    override fun onStop() {
        if (bound) unbindService(connection)
        bound = false
        service = null
        super.onStop()
    }
}
