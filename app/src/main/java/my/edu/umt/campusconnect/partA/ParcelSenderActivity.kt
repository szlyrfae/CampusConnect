package my.edu.umt.campusconnect.partA

import android.content.Intent
import android.os.Bundle
import android.os.Parcel
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import my.edu.umt.campusconnect.databinding.ActivityParcelSenderBinding

class ParcelSenderActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val binding = ActivityParcelSenderBinding.inflate(layoutInflater)
        setContentView(binding.root)

        binding.btnParcel.setOnClickListener {
            val i = Intent(this, StudentDetailActivity::class.java)
            i.putExtra(StudentDetailActivity.EXTRA_STUDENT, Student("Aina", "S12345", 3.65))
            startActivity(i)
        }

        binding.btnId.setOnClickListener {
            val i = Intent(this, StudentDetailActivity::class.java)
            i.putExtra(StudentDetailActivity.EXTRA_ID, 2)
            startActivity(i)
        }

        binding.btnTooBig.setOnClickListener {
            val i = Intent(this, StudentDetailActivity::class.java)
            // A multi-megabyte Intent can exceed Binder's transaction limit and crash the app.
            // Use a small payload to demonstrate transfer without triggering that failure.
            i.putExtra(StudentDetailActivity.EXTRA_DEMO_PAYLOAD, ByteArray(32 * 1024))
            startActivity(i)
        }

        binding.btnBench.setOnClickListener {
            binding.btnBench.isEnabled = false
            lifecycleScope.launch {
                try {
                    binding.tvResult.text = withContext(Dispatchers.Default) { benchmark() }
                } finally {
                    binding.btnBench.isEnabled = true
                }
            }
        }
    }

    private fun benchmark(): String {
        val p = Student("Aina", "S12345", 3.65)
        val s = StudentS("Aina", "S12345", 3.65)

        fun timeMs(write: (Parcel) -> Unit): Long {
            val t0 = System.nanoTime()
            repeat(5000) {
                val parcel = Parcel.obtain()
                write(parcel)
                parcel.recycle()
            }
            return (System.nanoTime() - t0) / 1_000_000
        }

        timeMs { it.writeParcelable(p, 0) } // warm-up
        timeMs { it.writeSerializable(s) }
        val parcelMs = timeMs { it.writeParcelable(p, 0) }
        val serialMs = timeMs { it.writeSerializable(s) }
        return "Parcelable: $parcelMs ms\nSerializable: $serialMs ms (5000 writes)"
    }
}
