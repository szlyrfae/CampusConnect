package my.edu.umt.campusconnect.partA

import android.os.Bundle
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import androidx.core.os.bundleOf
import androidx.fragment.app.Fragment
import androidx.fragment.app.activityViewModels
import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.ViewModel
import my.edu.umt.campusconnect.R

class HeaderFragment : Fragment(R.layout.fragment_header) {
    companion object {
        private const val ARG_TITLE = "arg_title"
        fun newInstance(title: String) = HeaderFragment().apply {
            arguments = bundleOf(ARG_TITLE to title)
        }
    }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        view.findViewById<TextView>(R.id.tvHeader).text =
            requireArguments().getString(ARG_TITLE)
    }
}

class InputFragment : Fragment(R.layout.fragment_input) {
    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        val et = view.findViewById<EditText>(R.id.etNote)
        view.findViewById<Button>(R.id.btnSendNote).setOnClickListener {
            parentFragmentManager.setFragmentResult(
                "note_request",
                bundleOf("note" to et.text.toString())
            )
        }
    }
}

class SharedViewModel : ViewModel() {
    private val _count = MutableLiveData(0)
    val count: LiveData<Int> = _count
    fun increment() {
        _count.value = (_count.value ?: 0) + 1
    }
}

class CounterFragment : Fragment(R.layout.fragment_counter) {
    private val shared: SharedViewModel by activityViewModels()

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        view.findViewById<Button>(R.id.btnPlus).setOnClickListener {
            shared.increment()
        }
    }
}

class DisplayFragment : Fragment(R.layout.fragment_display) {
    private val shared: SharedViewModel by activityViewModels()

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        val tvNote = view.findViewById<TextView>(R.id.tvNote)
        val tvCount = view.findViewById<TextView>(R.id.tvCount)

        parentFragmentManager.setFragmentResultListener("note_request", viewLifecycleOwner) { _, bundle ->
            tvNote.text = "Note: ${bundle.getString("note")}"
        }

        shared.count.observe(viewLifecycleOwner) {
            tvCount.text = "Count: $it"
        }
    }
}