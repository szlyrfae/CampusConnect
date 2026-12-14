package my.edu.umt.campusconnect.partE

import android.app.DatePickerDialog
import android.app.TimePickerDialog
import android.os.Bundle
import android.widget.EditText
import androidx.appcompat.app.AppCompatActivity
import androidx.core.os.bundleOf
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import my.edu.umt.campusconnect.R
import my.edu.umt.campusconnect.databinding.ActivityDialogBinding
import java.util.Calendar

class DialogActivity : AppCompatActivity() {
    private lateinit var binding: ActivityDialogBinding

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityDialogBinding.inflate(layoutInflater)
        setContentView(binding.root)

        supportFragmentManager.setFragmentResultListener("confirm_request", this) { _, result ->
            binding.tvResult.text = "Submitted: ${result.getBoolean("answer")}"
        }
        binding.btnConfirm.setOnClickListener {
            MaterialAlertDialogBuilder(this)
                .setTitle("Delete this record?")
                .setMessage("This cannot be undone.")
                .setNegativeButton("Cancel", null)
                .setPositiveButton("Delete") { _, _ -> binding.tvResult.text = "Deleted" }
                .show()
        }
        binding.btnSingle.setOnClickListener {
            val cities = arrayOf("Kuala Terengganu", "Kuala Lumpur", "Johor Bahru")
            var selected = 0
            MaterialAlertDialogBuilder(this)
                .setTitle("Choose a city")
                .setSingleChoiceItems(cities, selected) { _, which -> selected = which }
                .setNegativeButton("Cancel", null)
                .setPositiveButton("OK") { _, _ -> binding.tvResult.text = "City: ${cities[selected]}" }
                .show()
        }
        binding.btnMulti.setOnClickListener {
            val subjects = arrayOf("Android", "Web", "AI")
            val checked = booleanArrayOf(true, false, false)
            MaterialAlertDialogBuilder(this)
                .setTitle("Interests")
                .setMultiChoiceItems(subjects, checked) { _, which, isChecked -> checked[which] = isChecked }
                .setPositiveButton("OK") { _, _ ->
                    binding.tvResult.text = subjects.filterIndexed { index, _ -> checked[index] }.joinToString()
                }
                .show()
        }
        binding.btnInput.setOnClickListener {
            val view = layoutInflater.inflate(R.layout.dialog_input, null)
            val input = view.findViewById<EditText>(R.id.etInput)
            MaterialAlertDialogBuilder(this)
                .setTitle("Nickname")
                .setView(view)
                .setNegativeButton("Cancel", null)
                .setPositiveButton("Save") { _, _ -> binding.tvResult.text = "Hello, ${input.text}" }
                .show()
        }
        binding.btnDate.setOnClickListener {
            val date = Calendar.getInstance()
            DatePickerDialog(this, { _, year, month, day ->
                binding.tvResult.text = "Date: %04d-%02d-%02d".format(year, month + 1, day)
            }, date.get(Calendar.YEAR), date.get(Calendar.MONTH), date.get(Calendar.DAY_OF_MONTH)).show()
        }
        binding.btnTime.setOnClickListener {
            val time = Calendar.getInstance()
            TimePickerDialog(this, { _, hour, minute ->
                binding.tvResult.text = "Time: %02d:%02d".format(hour, minute)
            }, time.get(Calendar.HOUR_OF_DAY), time.get(Calendar.MINUTE), true).show()
        }
        binding.btnFragment.setOnClickListener {
            if (supportFragmentManager.findFragmentByTag("confirm") == null) {
                ConfirmDialogFragment().show(supportFragmentManager, "confirm")
            }
        }
    }
}
