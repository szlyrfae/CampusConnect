package my.edu.umt.campusconnect.partC

import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import my.edu.umt.campusconnect.databinding.ActivityWebsocketBinding

class WebSocketActivity : AppCompatActivity() {
    private lateinit var binding: ActivityWebsocketBinding
    private val client = OkHttpClient()
    private var socket: WebSocket? = null

    private fun log(line: String) = runOnUiThread {
        if (::binding.isInitialized) {
            binding.tvLog.append("$line\n")
            binding.scrollLog.post { binding.scrollLog.fullScroll(android.view.View.FOCUS_DOWN) }
        }
    }

    private val listener = object : WebSocketListener() {
        override fun onOpen(webSocket: WebSocket, response: Response) {
            log("Connected")
            runOnUiThread { binding.tvStatus.text = "Status: connected" }
        }

        override fun onMessage(webSocket: WebSocket, text: String) = log("Received: $text")

        override fun onClosing(webSocket: WebSocket, code: Int, reason: String) {
            log("Closing: $code $reason")
            webSocket.close(1000, null)
        }

        override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
            runOnUiThread { binding.tvStatus.text = "Status: closed" }
        }

        override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
            log("Failure: ${t.message ?: "connection error"}")
            runOnUiThread { binding.tvStatus.text = "Status: failed - try again" }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityWebsocketBinding.inflate(layoutInflater)
        setContentView(binding.root)
        binding.btnConnect.setOnClickListener {
            if (socket != null) {
                binding.tvStatus.text = "Already connecting or connected"
            } else {
                binding.tvStatus.text = "Status: connecting"
                val request = Request.Builder().url("wss://ws.postman-echo.com/raw").build()
                socket = client.newWebSocket(request, listener)
            }
        }
        binding.btnSend.setOnClickListener {
            val text = binding.etMessage.text.toString()
            val sent = socket?.send(text) ?: false
            log(if (sent) "Sent: $text" else "Not connected")
        }
        binding.btnDisconnect.setOnClickListener {
            socket?.close(1000, "user disconnected")
            socket = null
        }
    }

    override fun onStop() {
        socket?.close(1000, "screen hidden")
        socket = null
        client.dispatcher.cancelAll()
        super.onStop()
    }
}
