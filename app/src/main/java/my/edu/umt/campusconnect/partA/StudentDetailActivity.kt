package my.edu.umt.campusconnect.partA

import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.IntentCompat
import my.edu.umt.campusconnect.databinding.ActivityStudentDetailBinding

class StudentDetailActivity : AppCompatActivity() {
    companion object {
        const val EXTRA_STUDENT = "extra_student"
        const val EXTRA_ID = "extra_id"
        const val EXTRA_DEMO_PAYLOAD = "extra_demo_payload"
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val binding = ActivityStudentDetailBinding.inflate(layoutInflater)
        setContentView(binding.root)

        val student = IntentCompat.getParcelableExtra(intent, EXTRA_STUDENT, Student::class.java)
            ?: StudentRepository.find(intent.getIntExtra(EXTRA_ID, -1))

        val payloadSize = intent.getByteArrayExtra(EXTRA_DEMO_PAYLOAD)?.size
        binding.tvDetail.text = when {
            student != null -> "${student.name}\n${student.matric}\nCGPA ${student.cgpa}"
            payloadSize != null -> "Received a safe ${payloadSize / 1024} KB demo payload.\nAvoid sending large objects through Intents."
            else -> "Student not found"
        }
    }
}
