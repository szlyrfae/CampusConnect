from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT = Path(r"C:\S74785\NATIVE\CampusConnect\CSM3123_Chapter6_Communication_Lab_Report.docx")
doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(0.8)
sec.bottom_margin = Inches(0.8)
sec.left_margin = Inches(0.85)
sec.right_margin = Inches(0.85)

for style_name in ["Normal", "Title", "Subtitle", "Heading 1", "Heading 2", "Heading 3"]:
    s = doc.styles[style_name]
    s.font.name = "Times New Roman"
    s._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    if style_name == "Normal":
        s.font.size = Pt(11)
        s.paragraph_format.line_spacing = 1.1
        s.paragraph_format.space_after = Pt(6)
    elif style_name == "Title":
        s.font.size = Pt(19)
        s.font.bold = True
        s.font.color.rgb = RGBColor(0, 0, 0)
        s.paragraph_format.space_after = Pt(8)
    elif style_name == "Subtitle":
        s.font.size = Pt(12)
        s.font.color.rgb = RGBColor(70, 70, 70)
    elif style_name == "Heading 1":
        s.font.size = Pt(15)
        s.font.bold = True
        s.font.color.rgb = RGBColor(0, 0, 0)
        s.paragraph_format.space_before = Pt(14)
        s.paragraph_format.space_after = Pt(7)
        s.paragraph_format.keep_with_next = True
    elif style_name == "Heading 2":
        s.font.size = Pt(13)
        s.font.bold = True
        s.font.color.rgb = RGBColor(0, 0, 0)
        s.paragraph_format.space_before = Pt(10)
        s.paragraph_format.space_after = Pt(5)
        s.paragraph_format.keep_with_next = True
    else:
        s.font.size = Pt(11)
        s.font.bold = True
        s.font.color.rgb = RGBColor(0, 0, 0)
        s.paragraph_format.keep_with_next = True

# Remove the decorative default title border.
for border in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
    border.set(qn("w:val"), "nil")

def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)

def no_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))

def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)

def p(text="", style=None, bold_lead=None):
    para = doc.add_paragraph(style=style)
    if bold_lead and text.startswith(bold_lead):
        para.add_run(bold_lead).bold = True
        para.add_run(text[len(bold_lead):])
    else:
        para.add_run(text)
    return para

def add_hyperlink(paragraph, text, url):
    rel_id = paragraph.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rel_id)
    run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    props.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    props.append(underline)
    run.append(props)
    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)

def qa(question, answer):
    para = doc.add_paragraph()
    para.paragraph_format.keep_together = True
    r = para.add_run(question + " ")
    r.bold = True
    para.add_run(answer)
    return para

def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    t.autofit = False
    for i, head in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = str(head)
        shade(cell, "D9E2F3")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.name = "Times New Roman"
            run.font.size = Pt(9.5)
        if widths:
            cell.width = Inches(widths[i])
    repeat_header(t.rows[0])
    no_split(t.rows[0])
    for row in rows:
        cells = t.add_row().cells
        no_split(t.rows[-1])
        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            if widths:
                cells[i].width = Inches(widths[i])
            for para in cells[i].paragraphs:
                para.paragraph_format.space_after = Pt(2)
                para.paragraph_format.line_spacing = 1.0
                for run in para.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(9.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return t

def bullets(items):
    for item in items:
        para = doc.add_paragraph(style="List Bullet")
        para.paragraph_format.space_after = Pt(3)
        para.add_run(item)

def heading(text, level=1):
    doc.add_heading(text, level=level)

def task(title, slide):
    heading(f"{title}  |  Slide {slide}", 2)

# Cover
title = doc.add_paragraph(style="Title")
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.add_run("CSM3123 Chapter 6 Lab Report")
sub = doc.add_paragraph(style="Subtitle")
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub.add_run("Communication in Android")
doc.add_paragraph()
table(["Report details", "Entry"], [
    ("Course", "CSM3123"),
    ("Student name", "____________________________________________"),
    ("Matriculation number", "____________________________________________"),
    ("Lecturer", "____________________________________________"),
    ("Date", "____________________________________________"),
], [2.0, 4.9])
p("This report answers the prediction, explanation, review, comparison, and wrap-up questions in the Chapter 6 lab manual. The implementation examples refer to the CampusConnect project.")
p("Measurement note: IPC and serialization timings depend on the phone or emulator. No runtime device was available for this report, so device-specific numbers are not presented as measured facts. The report gives the expected comparison and the formula to calculate the ratio from the app's benchmark output.")

heading("Contents", 1)
bullets([
    "Lab 0 and component map",
    "Part A: In-app communication, A1 to A6",
    "Part B: Inter-process communication, B1 to B2",
    "Part C: Network and short-range communication, C1 to C3",
    "Part D: Telephony communication, D1 to D2",
    "Part E: User communication, E1 to E3",
    "Wrap-up decision table, security audit, and permission inventory",
])

heading("Purpose and communication categories", 1)
p("Android components communicate through framework mechanisms because one component should not depend on another component's private methods or memory. The appropriate mechanism depends on where the other endpoint lives and whether the exchange is one-time, continuous, remote, or user-facing.")
table(["Communication category", "Mechanisms", "CampusConnect example"], [
    ("Inside one app", "Explicit Intent, Activity Result API, Fragment Result, shared ViewModel", "Open a detail Activity or share a note between fragments"),
    ("Between processes", "Bound Service, Binder, Messenger, AIDL", "Send a message to the remote-process Messenger service"),
    ("Over a network", "HTTP/REST, Retrofit, OkHttp, WebSocket", "Load users from a server or exchange live messages"),
    ("Nearby devices", "Bluetooth Classic/BLE, Wi-Fi Direct, NFC", "Inspect radio capability and paired devices"),
    ("Phone network and user", "Dialer, SmsManager, Toast, Snackbar, dialogs, notifications", "Call or text with user control and communicate status"),
], [1.45, 2.45, 3.0])

heading("Lab 0: Project setup and component map", 1)
qa("Prediction: How can a login Activity open the home Activity if components cannot call each other's methods directly?", "It creates an explicit Intent naming the home Activity and calls startActivity(); it can put the user's name in the Intent extras or a Bundle.")
heading("Component map", 2)
table(["Component", "Role", "Where it appears", "Example"], [
    ("Activity", "A screen with a user interface", "A1-A5, D, E", "ExplicitSenderActivity opens ExplicitReceiverActivity."),
    ("Service", "Background or process work without its own UI", "B1-B2", "CounterService exposes a local Binder; MessengerService handles remote messages."),
    ("BroadcastReceiver", "Receives announcements or messages", "A6 and D2", "The airplane-mode receiver responds to a system broadcast; the SMS status receiver handles send results."),
    ("ContentProvider", "Shares data through content URIs and controlled access", "A4", "The image picker returns a content:// URI backed by a provider."),
], [1.1, 2.15, 1.3, 2.35])
qa("Challenge: How can the hub show a second line with the slide section without changing the Lab data class?", "The button text can include a newline and a second formatted line. In this project, the slide number is retained in each Lab entry and appended to the button label, so every task is linked to its slide section.")
qa("Theme checkpoint: Why use a Material theme?", "Material components such as Snackbar and MaterialAlertDialogBuilder expect a compatible AppCompat or Material theme. The project uses a Material 3 theme so these components render and operate correctly.")

heading("Part A: Inter-component communication", 1)
task("A1: Explicit Intent and extras", "5.2")
qa("Prediction: Which line names the explicit Intent target?", "The target is named in Intent(this, ExplicitReceiverActivity::class.java). That class reference makes the Intent explicit.")
qa("What does a Bundle add on top of putExtra?", "A Bundle groups several keyed values into one object. It is useful when a group of values should be assembled or passed together; the receiver still reads the same keys and types.")
qa("Why is an explicit Intent right for this case?", "The sender knows the exact Activity in the same app that should receive the request. Naming the class avoids asking Android to find an arbitrary app that handles an action.")
table(["A1 break-it change", "Expected result", "Lesson"], [
    ("Read the key as name instead of EXTRA_NAME", "The receiver falls back to (no name).", "Intent keys must match exactly; shared constants prevent typos."),
    ("Remove the receiver Activity from the manifest", "Starting it fails with ActivityNotFoundException.", "Every Activity must be declared."),
    ("Call finish() on the sender after startActivity", "Back exits the flow instead of returning to the sender.", "finish() removes the current Activity from the back stack."),
], [2.2, 2.2, 2.7])
qa("Challenge: How would an isInternational Boolean be added?", "Add EXTRA_IS_INTERNATIONAL as a constant, put the Boolean in the Bundle with putBoolean(), read it with getBoolean() in the receiver, and append the value to the greeting.")

task("A2: Implicit Intents, filters, and package visibility", "5.2")
qa("Prediction: What happens if no installed Activity can handle an implicit Intent?", "A direct startActivity() call throws ActivityNotFoundException. The app should catch it and show a useful message; CampusConnect does this in launchSafely().")
qa("Package visibility: Why can resolveActivity() report no browser even when one is installed, and what fixes it?", "Android 11 and later filter which installed apps an app can inspect. A matching <queries> intent for ACTION_VIEW and HTTPS lets CampusConnect see browsers for that lookup. It does not prevent launching an implicit Intent.")
table(["Intent part", "Where it appears", "CampusConnect value or example"], [
    ("Action", "Intent construction or filter", "ACTION_VIEW, ACTION_SEND, ACTION_SENDTO, or ACTION_DIAL."),
    ("Data", "Intent URI", "https://www.umt.edu.my, geo: for maps, mailto:, or smsto:."),
    ("Category", "Intent filter or launch resolution", "DEFAULT in the share receiver filter; LAUNCHER in the app's launcher filter."),
    ("Extras", "Intent or Bundle", "EXTRA_TEXT, EXTRA_EMAIL, EXTRA_SUBJECT, student data, or year."),
    ("Flags", "Intent flags", "FLAG_ACTIVITY_NEW_TASK is needed when launching an Activity outside an Activity context; it starts a new task/affects Recents and back-stack behavior."),
], [1.05, 2.05, 4.0])
qa("Why does Intent.createChooser() prevent a stuck default app?", "It presents a fresh system chooser for that share operation. The user can select an app for this send instead of having the request silently routed to one previously chosen default.")
qa("Why does the text-only receiver stop matching an image/* share?", "The filter declares MIME type text/plain. Android resolves by action, category, and data type, so image/* does not match that filter.")
table(["A2 break-it change", "Expected result", "Lesson"], [
    ("Omit android:exported on a filtered Activity", "The build fails on modern Android targets.", "Android 12 and later require an explicit exported value for components with filters."),
    ("Set exported=false on ShareReceiverActivity", "Other apps no longer see it in the chooser.", "Only externally reachable components should be exported."),
    ("Start an unsupported implicit action without handling the exception", "The app can crash with ActivityNotFoundException.", "Check or catch the no-handler case."),
], [2.2, 2.2, 2.7])

task("A3: Bundle, Parcelable, and the size limit", "5.3")
qa("Prediction: Which is faster to write to a Parcel, Parcelable or Serializable?", "Parcelable is expected to be faster because its fields are written in a compact, Android-specific format without Java serialization's general reflection-based process. The exact timing ratio depends on the device.")
qa("Why does sending an ID instead of a large object avoid TransactionTooLargeException?", "Binder transactions share a limited buffer of roughly 1 MB per process. A large object consumes that shared space. Sending a small key and loading the rest from a repository or database keeps the transaction small.")
qa("Give two differences between Parcelable and Serializable.", "Parcelable is Android-specific and explicitly controls how fields are written and reconstructed; it is generally faster and smaller for Android IPC. Serializable is a general Java interface and is simpler to declare, but is typically slower and has more serialization overhead.")
qa("What does @Parcelize save a developer from writing?", "It generates the Parcelable boilerplate, including the parcel constructor/CREATOR and field read/write methods, from the data class declaration.")
table(["Measurement", "How to report it"], [
    ("Parcelable writes", "Record the value printed by the 5,000-write benchmark on the target device."),
    ("Serializable writes", "Record the corresponding value on the same device and run."),
    ("Ratio", "Serializable time ÷ Parcelable time. Timings vary; the expected result is that Parcelable is faster."),
], [2.0, 4.9])
p("The project replaces the manual 2 MB crash exercise with a safe 32 KB transfer. It still demonstrates payload transfer while avoiding a deliberate process crash. The correct production approach remains to pass an ID and load the record at the destination.")
qa("Challenge: How can a selected student be transferred without sending a list of objects?", "Store the students in the repository, display them in a list, and pass only the selected index or stable student ID. The destination looks up that record.")

task("A4: Activity Result API", "5.4")
qa("Why did startActivityForResult need a request code, and why could it cause bugs?", "A request code let one Activity distinguish among several outstanding requests when results returned through the same callback. Reusing or mismatching integer codes could route a result to the wrong operation, and the result handling was not naturally tied to lifecycle-aware contracts.")
table(["Contract", "Input", "Output"], [
    ("GetContent", "A MIME type such as image/*", "A nullable Uri, commonly content://, or null if cancelled."),
    ("TakePicturePreview", "No input (Unit/null launch value)", "A nullable Bitmap preview or null."),
    ("RequestPermission", "A permission string", "A Boolean indicating grant or denial."),
], [1.7, 2.5, 2.7])
qa("Give two reasons startActivityForResult is deprecated.", "Activity Result APIs pair a named contract with its result callback, avoiding hand-managed request codes; they require registration before the Activity starts and integrate with lifecycle recreation so results can be delivered safely.")
qa("Which component serves the picked content:// image URI?", "A ContentProvider provides the image data and grants the calling app access through the returned URI.")
qa("Why register before launching, and what happens if ChoiceActivity is cancelled?", "The launcher must be registered before the owner reaches STARTED so the result callback is restored correctly. Pressing Back without choosing returns a non-OK result, which the app reports as Cancelled.")
qa("Challenge: What advantage does PickVisualMedia have over GetContent?", "The Android system photo picker gives access to selected media without asking the app for broad storage permission. The contract returns the selected media URI or null.")

task("A5: Fragments, Fragment Result, and shared ViewModel", "5.5")
qa("Prediction: After rotation, which remains: a note sent through Fragment Result or the shared counter?", "The shared ViewModel counter survives configuration change because its owner is the Activity's ViewModelStore. Fragment Result is a one-time event, not durable screen state; after the listener consumes it, the displayed note is not guaranteed to remain.")
qa("Why is it a bad idea for InputFragment to call a method on DisplayFragment directly?", "It creates a direct reference and lifecycle dependency between fragments. A fragment may be absent, recreated, or not yet attached, making the call brittle and potentially unsafe. Fragment Result communicates by a key and Bundle instead.")
qa("Choose a tool for a one-off 'item saved' message and a cart total shared by three screens.", "Use Fragment Result for the one-off saved event. Use a shared ViewModel with observable state for the continuously changing cart total.")
qa("Why does the note vanish while the count survives?", "The note is delivered as a one-time result and shown in a view; the receiving view is recreated on rotation and the event has already been consumed. The counter is model state in an Activity-scoped ViewModel, which is retained across configuration changes.")
qa("Challenge: How can HeaderFragment display a Student from A3?", "Add the Student as a Parcelable fragment argument in newInstance(), read it from arguments in onViewCreated(), and show its name. Do not retain a direct reference to another fragment.")

task("A6: Broadcast and BroadcastReceiver", "5.6")
qa("Why does Android 8 and later restrict most implicit manifest-declared broadcasts?", "Manifest receivers for broad implicit broadcasts can wake many apps repeatedly, draining battery and allowing unnecessary background work. Android limits this behavior so apps use explicit or dynamically registered receivers when appropriate.")
qa("System versus custom broadcast: give one example of each.", "The airplane-mode change is a system broadcast sent by Android. LAB_PING is a custom broadcast sent by CampusConnect to its own receivers.")
qa("When does manifest registration differ from registerReceiver()?", "Manifest registration is appropriate for supported broadcasts that must reach a component when the app is not running. Dynamic registration follows a component's lifecycle and is suitable for events needed only while that screen or process is active; it must be paired with unregisterReceiver().")
qa("Why setPackage(packageName) and RECEIVER_NOT_EXPORTED?", "setPackage confines the custom broadcast to CampusConnect. RECEIVER_NOT_EXPORTED prevents other apps from sending to a receiver that only needs internal messages, reducing spoofing and exposure.")
qa("Challenge: How can ACTION_BATTERY_LOW be added?", "Register another dynamic receiver with an IntentFilter for ACTION_BATTERY_LOW while the Activity is started, show a brief notification in the UI, and unregister the receiver in onStop().")
heading("Part A review", 2)
table(["Question", "Answer"], [
    ("Explicit versus implicit Intent", "Explicit names a component class; implicit describes an action/data request and lets Android resolve a handler."),
    ("What does android:exported control?", "Whether other apps can start the component. Declare it explicitly when an intent filter is present."),
    ("Why prefer Parcelable over Serializable?", "Parcelable is designed for Android parcel transfer and is generally faster and more compact."),
    ("What replaced startActivityForResult?", "The Activity Result API, using registered contracts and lifecycle-aware callbacks."),
    ("One-off versus continuous fragment communication", "Fragment Result for a one-off event; a shared ViewModel for continuous shared state."),
], [2.6, 4.3])

heading("Part B: Inter-process communication", 1)
task("B1: Bound Service with a local Binder", "5.7-5.8")
qa("Prediction: Is a bound-only service destroyed when its last client leaves? What if it was also started?", "A bound-only service is normally destroyed after the final client unbinds. A service that has also been started remains alive until it is stopped, even after clients unbind.")
table(["B1 sequence", "Expected lifecycle and counter", "Reason"], [
    ("Open, increment three times, leave, re-enter", "The bound-only service is destroyed; the next session creates a new service and counter starts again.", "The last binding ended, so no client keeps the bound-only service alive."),
    ("Start service, increment three times, leave, re-enter", "The started service remains; the counter continues while the service is still running.", "A started service has a lifetime independent of the bound client."),
    ("Stop service while screen remains bound, then leave", "The stop request removes the started state; after the final unbind the service is destroyed.", "Both started and bound lifetime conditions must be gone."),
], [2.15, 2.5, 2.25])
qa("Started versus bound service.", "A started service continues after the caller leaves until explicitly stopped. A bound service provides an interface to clients and lives while clients remain bound, unless it is also started.")
qa("What do onBind(), ServiceConnection, and bindService() do?", "onBind() returns the service's IBinder interface. ServiceConnection receives connection and disconnection callbacks. bindService() asks Android to connect the client and can create the service with BIND_AUTO_CREATE.")
qa("Why can this client cast the Binder?", "The Activity and service share the same process (their process IDs match). The Binder object is the actual LocalBinder instance, so the client can cast it and call getService().")
qa("Challenge: How can a second Activity see the same counter?", "Bind it to the same service with BIND_AUTO_CREATE and retrieve the same service instance from its LocalBinder. Both clients then call the same counter object.")

task("B2: Messenger IPC", "5.7, 5.9")
qa("Prediction: What happens if the B1 local Binder cast is attempted across processes? What class does the client receive?", "The cast fails with ClassCastException because a remote process exposes a proxy, not the service's local Binder subclass. The client receives a BinderProxy and should use a defined IPC interface such as Messenger or AIDL.")
table(["Comparison", "Messenger", "AIDL"], [
    ("Interface", "Message codes and Bundles", "A declared interface with typed methods"),
    ("Concurrency", "One Handler processes messages sequentially", "Calls may arrive on multiple Binder threads; service code must be thread-safe"),
    ("Complexity", "Simple to implement for a small command set", "Generated proxy/stub code and interface maintenance"),
    ("Best fit", "A few simple asynchronous requests/replies", "Many methods, typed calls, or concurrent clients"),
], [1.45, 2.75, 2.7])
qa("Why are Messenger requests handled one at a time?", "Messenger sends each Message to one Handler and Looper queue. The Handler processes the queued messages sequentially on its looper thread.")
qa("Why is IPC unsuited to many tiny calls?", "Each call must cross the process boundary and marshal data through Binder, adding scheduling, copying, and synchronization overhead. Batch data or use a coarser request instead.")
qa("Would the MSG_ADD challenge be better as AIDL?", "Not for one small add command: Messenger remains simpler. AIDL becomes more useful if the service grows many typed operations or must serve concurrent clients, in which case the implementation must be thread-safe.")
qa("Why can apps not read each other's memory?", "Android places apps in separate processes and assigns each an app identity/UID. Process isolation prevents one app from directly reading another app's memory and supports the platform security boundary.")
qa("What is Binder, and who normally uses it directly?", "Binder is Android's IPC transport and object-reference system. Framework components such as bound services, Messenger, and AIDL use it; most app developers use those abstractions instead of raw Binder calls.")
qa("When should I choose a local Binder, Messenger, or AIDL?", "Use a local Binder for same-process direct service access, Messenger for simple sequential message-based IPC, and AIDL for a larger typed interface or concurrent IPC needs.")
qa("What protections should an exported service have?", "Export it only when external access is required, require a signature-level permission for trusted same-developer clients, and validate incoming caller data/requests.")
qa("IPC benchmark: how should the local-call and Messenger measurements be compared?", "Record local 1,000-call time in microseconds and Messenger 1,000-round-trip time in milliseconds on the same device. Convert the Messenger value to microseconds, then divide by the local value. IPC is expected to be several orders of magnitude slower; exact results vary by device and run.")
table(["B2 break-it change", "Expected outcome", "Lesson"], [
    ("Cast the remote Binder to LocalBinder", "ClassCastException.", "Use a remote IPC contract; a proxy is not the local class."),
    ("Remove android:process=:remote", "Both PIDs become the same; Messenger still works.", "The process declaration creates the boundary for this demo."),
    ("Send an unknown message code", "The service ignores it and sends no recognized reply.", "Validate message types and handle unknown commands intentionally."),
], [2.25, 2.15, 2.5])

heading("Part B review", 2)
table(["Question", "Answer"], [
    ("Why can apps not read each other's memory?", "Separate app processes and UIDs enforce isolation."),
    ("What is Binder?", "The IPC mechanism underneath services, Messenger, and AIDL; raw Binder is rarely used directly."),
    ("When choose local Binder, Messenger, AIDL?", "Same process; simple sequential messages across processes; larger typed/concurrent interfaces, respectively."),
    ("How protect an exported service?", "Use a least-privilege permission and validate callers and incoming data."),
], [2.6, 4.3])

heading("Part C: Network and nearby-device communication", 1)
task("C1: HTTP/REST with Retrofit and OkHttp", "5.10")
qa("Prediction: Which box does application code call directly?", "The application calls the API interface method. Retrofit implements that interface, OkHttp performs the HTTP transport and interceptors, and the remote server returns the response.")
table(["Layer", "Responsibility"], [
    ("API interface", "Declares endpoint methods and request parameters."),
    ("Retrofit", "Creates the implementation, maps HTTP endpoints, and converts JSON into Kotlin data objects."),
    ("OkHttp", "Opens and manages HTTP connections, timeouts, TLS, and interceptors."),
    ("Server", "Receives the request and returns an HTTP status and response body."),
], [1.65, 5.25])
qa("What does OkHttp do, and what does Retrofit add?", "OkHttp performs the network exchange and offers connection, timeout, and interceptor features. Retrofit maps annotated interface methods to HTTP endpoints and converts response bodies into app models.")
qa("What is an interceptor? Give one real use.", "An interceptor observes or modifies a request/response in the OkHttp pipeline. It can log requests for debugging, attach an authorization header, or measure latency.")
table(["HTTP method/status", "Meaning"], [
    ("GET", "Read or retrieve a resource."),
    ("POST", "Create or submit a resource/action."),
    ("PUT", "Replace or update a resource."),
    ("DELETE", "Remove a resource."),
    ("200", "Successful request."),
    ("404", "Requested resource was not found."),
    ("500", "Server encountered an internal error."),
], [2.0, 4.9])
qa("Which catch handles user 9999, and why not IOException?", "HttpException handles the 404 because the server successfully received and answered the request with an error status. IOException is for transport failures such as DNS, timeouts, or no connection.")
qa("How does Callback style differ from coroutines?", "Both avoid blocking the main thread. A Retrofit callback uses enqueue() and delivers a result callback; suspend functions with coroutines let the request read sequentially while the coroutine is suspended.")
table(["C1 failure", "Expected outcome", "Correct practice"], [
    ("Remove INTERNET permission", "Network requests fail because the app is not permitted to access the network.", "Declare INTERNET for network access."),
    ("Use public http:// instead of https://", "Android blocks cleartext traffic by default.", "Use HTTPS; allow cleartext only for a trusted local development host."),
    ("Call execute() on the main thread", "NetworkOnMainThreadException or a frozen UI.", "Use a suspend call in a coroutine or enqueue() callback."),
    ("Use enqueue() callback style", "The result callback arrives on the main thread by default.", "Update UI from the callback without blocking."),
], [2.0, 2.65, 2.25])
qa("Challenge: How can a tapped user row show an ID and email?", "Add a row click callback in UserAdapter and show a MaterialAlertDialogBuilder with the selected user's ID and email. Keep the request in the Activity/adapter boundary rather than doing network work from a view holder.")

task("C2: HTTP versus WebSocket", "5.11")
qa("Can an HTTP server tell the app about a new message without being asked?", "Not with an ordinary request/response exchange. The client must make another request or use a separate push mechanism. A WebSocket keeps a connection open so either endpoint can send data.")
qa("How many connections are used for ten WebSocket messages?", "Normally one persistent WebSocket connection carries all ten messages until it is closed or fails.")
table(["Feature", "HTTP", "WebSocket"], [
    ("Connection", "Separate request/response exchanges, commonly over reusable HTTP connections", "One persistent two-way connection"),
    ("Who speaks first?", "The client initiates each request", "Either client or server can send after connection setup"),
    ("Best for", "Ordinary pages, records, and occasional data requests", "Live chat, real-time status, or frequent two-way updates"),
], [1.45, 2.75, 2.7])
qa("Give one group-project feature suited to WebSocket and one suited to HTTP.", "Live chat or a live campus shuttle position suits WebSocket because updates can arrive at any time. Loading a course list or student profile suits HTTP because it is a discrete request for ordinary data.")
table(["C2 break-it change", "Expected result", "Lesson"], [
    ("Send before connecting", "send() returns false and the UI reports Not connected.", "Check connection state and return values."),
    ("Use a nonexistent host", "onFailure reports an unknown host or connection failure.", "Show a failure state and provide a retry path."),
    ("Update a view directly inside a background callback", "CalledFromWrongThreadException.", "Post UI updates to the main thread."),
    ("Do not close the socket in onStop", "The connection can remain active while the screen is hidden.", "Close persistent connections when no longer needed to save battery."),
], [2.25, 2.35, 2.3])
qa("Challenge: What should a reconnect Snackbar do?", "When onFailure fires, show a Snackbar with a Reconnect action that opens a fresh WebSocket if the Activity is still active. Keep UI updates on the main thread and avoid duplicate simultaneous connections.")

task("C3: Bluetooth, Wi-Fi Direct, and NFC", "5.12-5.13")
qa("Which technology fits (a) a nearby 500 MB video without a router, (b) reading a museum tag, and (c) heart-rate readings?", "(a) Wi-Fi Direct for high-throughput peer-to-peer transfer, (b) NFC for a very short-range tag interaction, and (c) Bluetooth Low Energy for low-power sensor data.")
table(["Property", "NFC", "Bluetooth Classic", "Bluetooth LE", "Wi-Fi Direct"], [
    ("Typical range", "A few centimetres", "Several metres", "Several metres; often longer depending on devices", "Tens of metres in typical environments"),
    ("Relative speed", "Low", "Moderate", "Low to moderate", "High"),
    ("Power use", "Very low; brief interaction", "Moderate", "Low", "Higher than BLE"),
    ("Needs a router?", "No", "No", "No", "No; devices form a peer-to-peer group"),
    ("Typical use", "Tags, tap-to-read, setup", "Audio and peripherals", "Sensors and wearables", "Large nearby file transfer"),
    ("Android 12+ permission or note", "NFC permission is normal; hardware must exist and be enabled", "BLUETOOTH_CONNECT runtime permission for protected device operations", "BLUETOOTH_CONNECT for paired-device access; scanning also needs BLUETOOTH_SCAN", "No router; discovery/API requirements vary by Android version"),
], [1.35, 1.35, 1.4, 1.35, 1.45])
qa("What are the three Bluetooth connection steps?", "Scan for devices, pair/bond with the chosen device, then connect and exchange data using the appropriate Bluetooth profile or protocol.")
qa("Why is Android Beam no longer available, and what is used instead?", "Android Beam was removed from Android. Quick Share is the current nearby sharing option; it discovers devices with Bluetooth and transfers directly over local Wi-Fi. NFC remains useful for tag reading and short-range interactions. See ")
add_hyperlink(doc.paragraphs[-1], "Android Quick Share", "https://www.android.com/quick-share/with-android/")
qa("What is the purpose of runtime capability checks?", "Emulators and tablets may not have Bluetooth, BLE, Wi-Fi Direct, or NFC hardware. The app should query available features and handle missing hardware or disabled radios instead of assuming every device supports them.")
qa("Challenge: What does a five-second BLE scan require?", "Check/request BLUETOOTH_SCAN at runtime on Android 12 and later, start scanning with BluetoothLeScanner, collect device names safely, and stop the scan after five seconds or when the screen stops.")

heading("Part D: Telephony communication", 1)
task("D1: Phone calls", "5.14")
qa("Which action needs permission, and why is direct calling harder?", "ACTION_CALL places the call directly and requires CALL_PHONE permission. ACTION_DIAL opens the dialer for the user to review and confirm, so it does not need that permission. Direct calling has a greater privacy and financial impact.")
table(["Choice", "ACTION_DIAL", "ACTION_CALL"], [
    ("What happens", "Opens the dialer with the number filled in; the user confirms.", "Starts the call directly."),
    ("Permission", "None.", "CALL_PHONE, declared and granted at runtime."),
    ("Default choice", "Preferred for a staff directory or ordinary contact action because the user retains control.", "Only when the app's core feature clearly requires immediate calling and the user has granted permission."),
], [1.65, 2.6, 2.6])
qa("What does CampusConnect do if CALL_PHONE is denied?", "It explains the denial and falls back to ACTION_DIAL, allowing the user to choose whether to place the call.")
qa("Why does Google Play restrict call-related permissions?", "Call-related capabilities can place calls or expose sensitive call information, so unnecessary access creates privacy, abuse, and unexpected-charge risks. Call Log permissions are tightly restricted; a direct-call feature should be clearly needed by the app and request CALL_PHONE only when the user chooses that feature. See ")
add_hyperlink(doc.paragraphs[-1], "Google Play's permissions policy", "https://support.google.com/googleplay/android-developer/answer/10208820")
qa("How is a phone number validated?", "Trim spaces and separators, then accept an optional leading plus followed by a plausible 7-15 digits. Reject invalid input before creating the tel: URI.")
qa("Challenge: How can a staff list prefill PhoneActivity?", "Pass a validated number as an explicit Intent extra. PhoneActivity reads it in onCreate and fills etNumber, while retaining validation before dialing.")

task("D2: SMS", "5.15")
qa("Will a 400-character SMS be one part, and how does the app learn whether it was sent?", "It may be split into multiple SMS parts depending on the alphabet/encoding and carrier limits. SmsManager.divideMessage() returns the parts; each sent PendingIntent reports the result through a BroadcastReceiver.")
qa("Compare the two SMS approaches and when to choose each.", "ACTION_SENDTO with an smsto: URI opens the user's SMS app with the number and text filled in; the user reviews and sends, and no SEND_SMS permission is needed. SmsManager sends directly after runtime SEND_SMS permission, but Google Play restricts the SMS permission group: an app generally must be the default SMS or Assistant handler or qualify for an approved exception. Ordinary apps should prefer the SMS-app flow. See ")
add_hyperlink(doc.paragraphs[-1], "Google Play's SMS and Call Log policy", "https://support.google.com/googleplay/android-developer/answer/10208820")
qa("What do divideMessage() and the PendingIntent do?", "divideMessage() splits long text into carrier-sized parts. A PendingIntent lets the system deliver a completion result for each part to the app's receiver, even after the send request has returned.")
qa("How is SMS the same trade-off as ACTION_DIAL versus ACTION_CALL?", "In both cases, handing the action to the system app gives the user control and avoids a sensitive permission. Performing the action directly requires permission and stronger justification.")
qa("What should happen for empty or invalid number/message fields?", "The app should stop before launching or sending and display a clear validation message. It should never call SmsManager with empty input.")
qa("What permission would incoming-SMS reading require, and what is the policy concern?", "It requires RECEIVE_SMS. Google Play generally requires an app using the SMS permission group to be the default SMS or Assistant handler, unless an approved exception applies. Ordinary apps should avoid reading SMS and use a user-mediated path.")
qa("Challenge: How would PickContact be used?", "Register ActivityResultContracts.PickContact(), launch it from a button, receive the selected contact URI, and query the phone number only with the appropriate contact access or a user-mediated contact picker flow. Handle null/cancelled results.")
heading("Part D scenario worksheet", 2)
table(["Scenario", "Mechanism", "Permission"], [
    ("Student taps a lecturer's number in a staff directory", "ACTION_DIAL", "None"),
    ("Taxi app calls the driver immediately after the user taps Call driver", "ACTION_CALL", "CALL_PHONE at runtime"),
    ("App sends a one-time code to the user's own number", "Usually open the SMS app; direct SmsManager only when justified", "None for SMS app; SEND_SMS for direct send"),
    ("Chat app wants to read incoming SMS", "SMS_RECEIVED receiver / SMS APIs", "RECEIVE_SMS; restricted to qualifying apps"),
], [2.7, 2.55, 1.6])

heading("Part E: Communication with the user", 1)
task("E1: Toast and Snackbar", "5.16")
qa("Which can carry an action button, and which needs a view to attach to?", "A Snackbar can carry an action such as UNDO and attaches to a view in the current screen. A Toast is a brief system message without an action button and does not attach to a screen view.")
table(["Use", "Toast", "Snackbar"], [
    ("Action button", "No", "Yes, for example UNDO"),
    ("Needs a view", "No screen anchor", "Yes; can be anchored above a control"),
    ("Best for", "Brief, low-priority confirmation such as Saved", "A contextual message that may need a user response"),
], [2.0, 2.45, 2.45])
qa("Why use a Snackbar for deletion?", "It stays in context and can offer an Undo action. A Toast is brief and cannot provide a button, so it cannot reliably support reversal.")
qa("What are the lessons from the E1 break-it cases?", "A Snackbar requires a compatible Material/AppCompat theme. Anchoring avoids covering important controls. Custom Toast views are restricted on modern Android, so standard Toast text should be used.")
qa("Challenge: How can delete/undo work for a RecyclerView row?", "Remove the row and keep its item plus original position temporarily. Show an Undo Snackbar; if tapped, reinsert at that position. If dismissed, finalize the deletion.")

task("E2: Dialogs", "5.17")
qa("What happens to a plain AlertDialog and a DialogFragment on rotation?", "A plain AlertDialog is tied to the Activity window and is generally dismissed or can leak when the Activity is recreated. DialogFragment is managed by FragmentManager and can be restored across configuration changes.")
qa("When is a dialog better than a Snackbar, and when is it worse?", "A dialog is better when the user must make a focused decision or enter a small amount of information before continuing. It is worse for routine status messages because it interrupts the current task and blocks interaction.")
qa("Why does DialogFragment survive rotation?", "FragmentManager saves and restores the fragment as part of Activity recreation, allowing the dialog to be rebuilt and reattached. A plain dialog is not managed as a fragment and is tied to the old window.")
qa("Which of the seven dialog types would fit a group project?", "A confirmation dialog fits deleting an event; a single-choice dialog fits selecting a campus; a multi-choice dialog fits interests; an input dialog fits a nickname; DatePickerDialog fits event dates; TimePickerDialog fits meeting times; DialogFragment fits a confirmation that should survive rotation.")
qa("What are the lessons from E2 break-it cases?", "Calendar month values are zero-based, so add one for display. Fragment Result keys must match exactly. Dialogs become crowded when asked to present long content or too many actions; use a screen or form for complex work.")
qa("Challenge: How can date-picker cancellation be reported?", "Set a DatePickerDialog.OnCancelListener and show a Snackbar saying No date chosen. Keep the result non-blocking and do not treat cancellation as a selected date.")

task("E3: Notifications", "5.18")
qa("Why does the user own a channel's importance after it is created?", "Importance controls how intrusive notifications are, so users must be able to reduce or silence them. Keeping that choice with the user prevents an app from repeatedly escalating alerts after setup.")
table(["Notification element", "Role"], [
    ("Channel", "Groups notifications by purpose and exposes user-controlled importance/settings."),
    ("Notification builder", "Sets the content, title, icon, channel, behavior, and display details."),
    ("PendingIntent", "Describes the action to perform later when the user taps the notification, even if the app process is not running."),
    ("POST_NOTIFICATIONS permission", "On Android 13+, lets the app request user consent to show notifications."),
], [2.15, 4.75])
qa("Give good and bad choices of importance.", "Good: a routine course update uses default importance, while an imminent exam-room change may justify a high-priority channel if it is genuinely urgent. Bad: marking every routine reminder as urgent creates intrusive banners and trains users to mute the app.")
qa("Why does PendingIntent work when the app is not running?", "It is a token registered with the system that describes a future operation. The system can start the target component and deliver the saved Intent when the user taps, without requiring the app process to remain alive.")
qa("What do the E3 break-it cases teach?", "If notification permission is denied, explain and provide a Settings path. A channel must exist before a notification uses it. Channel importance is user-controlled after creation. PendingIntent must declare mutability, and immutable is the safe default when mutation is unnecessary.")
qa("Challenge: How would a Snooze action work?", "Add a NotificationCompat.Action whose immutable PendingIntent targets an internal receiver. The receiver schedules a new notification after ten seconds using an appropriate delayed-work mechanism; the receiver should be non-exported and the notification permission must still be respected.")
heading("Part E worksheet", 2)
table(["Situation", "Best mechanism", "Reason"], [
    ("File saved after tapping Save", "Toast (Snackbar is also acceptable)", "Brief, low-priority confirmation."),
    ("An email was deleted and may be restored", "Snackbar with Undo", "Offers a short recovery action in context."),
    ("Delete your account?", "AlertDialog", "Requires a deliberate decision before an important action."),
    ("An order shipped while the app was closed", "Notification", "Needs to reach the user outside the active screen."),
    ("The user must pick a birth date", "DatePickerDialog", "A structured date input is easier and less error-prone than free text."),
], [2.6, 1.8, 2.5])

heading("Wrap-up 1: Choose the mechanism", 1)
table(["#", "Situation", "Mechanism"], [
    ("1", "Login screen opens home and passes the user name", "Explicit Intent with extras or Bundle"),
    ("2", "Profile screen lets the user pick a gallery photo", "Activity Result API, GetContent or PickVisualMedia"),
    ("3", "Detail fragment tells list fragment 'item saved'", "Fragment Result API"),
    ("4", "Three fragments share a shopping-cart total", "Activity-scoped shared ViewModel with observable state"),
    ("5", "App reacts when airplane mode changes", "Dynamically registered BroadcastReceiver while relevant screen is active"),
    ("6", "Controller app tells a music service in another process to pause", "Messenger for a small command set; AIDL if a larger/concurrent interface is needed"),
    ("7", "App loads a product list from a server", "Retrofit with OkHttp over HTTPS"),
    ("8", "Live chat shows messages as soon as they arrive", "WebSocket"),
    ("9", "Item deleted with a chance to undo", "Snackbar with Undo"),
    ("10", "Order shipped while app is closed", "Notification"),
], [0.4, 3.55, 2.95])

heading("Wrap-up 2: Best-practice audit", 1)
heading("Security", 2)
table(["Audit item", "Answer for CampusConnect"], [
    ("Explicit exported values; only externally needed components are public", "All components declare android:exported. ShareReceiverActivity is exported for external text shares. MainActivity must also be exported because it has the launcher filter; the manual's 'only ShareReceiverActivity is true' check omits this launcher requirement. Other internal Activities and Services are not exported."),
    ("Validate data arriving from outside", "Yes. Shared text is capped, Messenger text is limited, phone numbers are checked, and SMS fields are validated."),
    ("Custom broadcasts stay inside the app", "Yes. The ping uses setPackage(packageName) and dynamic receivers use RECEIVER_NOT_EXPORTED. SMS status broadcasts are also internal."),
    ("No public cleartext HTTP", "Yes. Retrofit uses HTTPS. Any cleartext exception should be limited to a local development host and removed before release."),
    ("Protect any service that becomes externally bindable", "Yes. Keep it non-exported by default. If external binding is necessary, require a signature permission and validate callers."),
], [2.55, 4.35])
heading("Performance and battery", 2)
table(["Audit item", "Answer for CampusConnect"], [
    ("No network call on the main thread", "Yes. Retrofit suspend calls run in lifecycleScope; WebSocket callbacks are handled asynchronously."),
    ("Close WebSocket in onStop", "Yes. The socket is closed and queued calls are cancelled when the screen stops."),
    ("Pair dynamic receiver registration with unregistration", "Yes. A6 and SMS status receivers are unregistered in onStop; service bindings are also released."),
    ("No large object in an Intent", "Yes. The demo uses a bounded payload; real records should be loaded by ID."),
    ("No chatty IPC benchmark in production", "The 1,000-message button is a teaching benchmark. Remove or clearly label it as a debug/demo feature in a production app."),
], [2.55, 4.35])
qa("For three features of a campus group project, what is the simplest suitable mechanism?", "(1) Open an event-detail screen and pass its event ID with an explicit Intent; a remote service is unnecessary for one in-app navigation. (2) Load the event list with Retrofit/HTTP; WebSocket is unnecessary unless events must update live. (3) Notify the user about a registration deadline with a notification; a continuously running service would be unnecessarily heavy.")

heading("Permission inventory", 2)
table(["Permission", "Used in", "Type", "Keep in the complete lab app? Why"], [
    ("INTERNET", "C1 and C2", "Normal", "Yes. Retrofit and WebSocket require network access."),
    ("ACCESS_COARSE_LOCATION", "A4 permission demo", "Runtime", "Yes for this lab demonstration; remove if the final app has no location feature."),
    ("BLUETOOTH_CONNECT", "C3", "Runtime on Android 12+", "Yes for paired-device access in the radio lab; otherwise remove from a project that does not use Bluetooth."),
    ("NFC", "C3", "Normal", "Yes for the NFC capability demonstration; remove if no NFC feature is planned."),
    ("CALL_PHONE", "D1", "Runtime", "Yes for the direct-call demonstration; ACTION_DIAL alone does not need it."),
    ("SEND_SMS", "D2", "Runtime", "Yes for the direct-SMS demonstration; the SMS-app flow does not need it."),
    ("POST_NOTIFICATIONS", "E3", "Runtime on Android 13+", "Yes for notification posting; request it only when the user tries to enable notifications."),
], [1.45, 1.2, 1.45, 2.8])
p("For a smaller release app, keep only permissions required by shipped features. The lab intentionally includes demonstrations for multiple technologies, so its permission list is broader than a single-purpose product.")

heading("Final review", 1)
table(["Review question", "Answer"], [
    ("Why can one app not directly read another app's memory?", "Android isolates apps in separate processes and UIDs."),
    ("What does Intent.createChooser() change?", "It asks the user to choose a handler for that specific operation."),
    ("When is WebSocket preferable to HTTP?", "When either endpoint needs to send frequent, low-latency updates over a persistent connection."),
    ("Why use IDs rather than large Intent payloads?", "IDs keep Binder transactions small and let the destination retrieve current data."),
    ("How should permissions be requested?", "Declare the permission, explain it in context where useful, request at runtime when needed, and handle denial with a safe alternative."),
    ("What is the general mechanism-selection rule?", "Choose the least complex mechanism that meets the communication need, while preserving lifecycle safety, privacy, and user control."),
], [2.65, 4.25])

heading("Conclusion", 1)
p("The lab demonstrates that Android communication should match the location and lifetime of the other endpoint. Intents and fragment APIs serve in-app exchanges; Binder abstractions serve process boundaries; Retrofit and WebSocket serve network patterns; radios serve nearby interactions; and system-mediated dialer, SMS, and notification flows preserve user control. Lifecycle pairing, input validation, least privilege, bounded payloads, and appropriate UI feedback prevent common crashes and reduce unnecessary work.")
p("Source: CSM3123 Chapter 6 Lab Communication in Android, supplied course PDF, pages 1-52. The question order and answer topics follow the lab tasks, part worksheets, and wrap-up answer key.")
heading("References", 1)
p("Google Play Developer Policy, Use of SMS or Call Log permission groups.")
add_hyperlink(doc.paragraphs[-1], "Official policy", "https://support.google.com/googleplay/android-developer/answer/10208820")
p("Android, Quick Share for Android.")
add_hyperlink(doc.paragraphs[-1], "Official product information", "https://www.android.com/quick-share/with-android/")

# Footer label and page number field.
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.LEFT
footer.paragraph_format.tab_stops.add_tab_stop(Inches(6.8), WD_TAB_ALIGNMENT.RIGHT)
footer.add_run("CSM3123 Chapter 6 Lab Report")
footer.add_run("\t")
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
footer._p.append(field)

doc.core_properties.title = "CSM3123 Chapter 6 Lab Report: Communication in Android"
doc.core_properties.subject = "Answers to lab predictions, explanations, comparisons, reviews, and wrap-up questions"
doc.core_properties.author = ""
doc.save(OUT)
print(OUT)
