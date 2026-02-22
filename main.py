import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.core.text import LabelBase
from kivy.config import Config
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.factory import Factory
from functools import partial
import time
from study_database import StudyDatabase
from graph_generator import generate_dark_mode_radar_chart
import re
import sys

# So that the window cannot be resized
Config.set("graphics", "resizable", "1")  # 0 being off 1 being on as in true/false
# Config.set("graphics", "width", "440")
Config.set("graphics", "height", "780")


class MyRoot(BoxLayout):
    """
    Here is a note of all the variables in this class, not a widget:
        - study_db: instance of the StudyDatabase class
        - next_topic: A tuple in the form (topic to study next (str), confidence)
        - next_subject_to_study: The next subject to study (str)
        - timer: a Clock instance used to create a stopwatch while studying
        - study_popup: an instance of the currently opened study popup
        - confidence_popup: an instance of the currently opened confidence popup
    """

    def __init__(self):
        super(MyRoot, self).__init__()
        # Get an instance of the study database
        self.study_db = StudyDatabase(sys.argv[1])
        # Now we can get the next subject etc.
        self._reset_update_topic()
        # Reset the home page
        self._reset_home_page()

    """
    A short hand that will - reset all the texts etc. of the main page, recycling code!
    """

    def callback_select_subject_spinner(self, subject):
        self._reset_update_topic(subject)
        self._reset_home_page()

    def _reset_home_page(self):
        # Set the graph image
        self.subject_graph.source = self._generate_graph()
        self.study_next_label.text = "Study Next: "

        self.topic_to_study.text = (
            "[size=68]"
            + self.next_topic[0]
            + "[/size]        "
            + str(self.next_topic[1])
            + " mins"
        )
        # update the values for the spinner
        self.add_topic_subject_spinner.values = self.study_db.subjects
        self.subject_study_next_spinner.values = self.study_db.subjects
        # A default one
        self.subject_study_next_spinner.text = self.next_subject_to_study

        # Update how long we studied today
        self.studied_today_label.text = self._format_minutes(
            self.study_db.get_today_study_time()
        )

    """
    A short hand that will do the following:
        -Will pick a new topic (and if wanted, subject) for the study database and set those in the global variables
        -Will update all the current subjects

    Args (optional):
        - Subject : Means that the topic can only be from this subject
    """

    def _reset_update_topic(self, subject=None):
        # Update each subjects
        for i in self.study_db.get_subjects():  # Do it again to update the subjects
            self.study_db._update_subject(i)
        # Now save the new subjects
        self.subjects = self.study_db.get_subjects
        if subject == None:
            subject = self.study_db.next_subject_to_study()
        self.next_subject_to_study = subject
        self.next_topic = self.study_db.next_topic_to_study(subject)

    """
        Generates a radar plot using the graph_generator file of the confidences in every subject
        NOTE: This function is synchronous and takes time to exeecute. TODO: make this IO asynchronous
        Returns - The relative file path of the png output
    """

    def _generate_graph(self, filename="subject_radar_plot.png") -> str:
        # First get a fancy dictionary of the confidences
        input_dict = dict()
        for i in self.study_db.subjects:
            print("subject is:", i)
            input_dict[i] = self.study_db.get_subject_details(i)["Confidence"]
        generate_dark_mode_radar_chart(input_dict, filename)

        return "assets/" + filename

    """
        Uses the study database to add a topic. Will show a GUI problem if a field is not filled, but also shows a popup
        if completed
    """

    def add_topic(self):
        if self.add_topic_textinput.text == "":
            self._open_popup("Invalid Field", "You did not specify\n the topic name.")
            return
        if self.est_time_textinput.text == "":
            self._open_popup(
                "Invalid Field",
                "You did not estimate how\n long it will take to study\n this topic.",
            )
            return
        if self.add_topic_subject_spinner.text == "Pick a subject...":
            self._open_popup(
                "Invalid Field", "Please pick which subject\n this topic belongs to."
            )
        est_time = 0
        try:
            est_time = self.myAtoi(self.est_time_textinput.text)
            if est_time < 1:
                raise ValueError("Number must be greater than 0")
        except ValueError as e:
            self._open_popup(
                "Invalid Field",
                "Estimated Time must be,\n or start with, a number\n greater than 0",
            )

        # Errors have been handled, we can actually do it now
        result = self.study_db.add_topic(
            self.add_topic_subject_spinner.text.strip(),
            self.add_topic_textinput.text.strip(),
            4,  # You covered it in class that day, so confidence isn't 0, but you still will need to revise again
            self.est_time_textinput.text,
        )
        # Reset the study database
        self._reset_update_topic()
        if result == 0:
            # Show complete text
            self._open_popup(
                "Topic Added",
                f"The Topic, {self.add_topic_textinput.text}\n has been successfully added to \n{self.add_topic_subject_spinner.text}",
            )
            # Set the graph image
            self.subject_graph.source = self._generate_graph()
            return
            # Show complete text
            self._open_popup(
                "Topic Not Added",
                f"That Topic either already \nexists in that subject or\n the subject does not exist.",
            )

    """
    Callback for the edit text at the bottom to add a subject. Graphically handles errors using the 
    custom popup.
    """

    def add_subject(self):
        if self.add_subject_textinput.text == "":
            self._open_popup(
                "No Subject",
                "C'mon, why would you\n even press that if you \n didn't add a subject?",
            )
            return

        result = self.study_db.add_subject(
            self.add_subject_textinput.text.strip().title()
        )
        # Update the study database
        self._reset_update_topic()
        if result == 0:
            self._open_popup(
                "Added Subject Successfully",
                f"{self.add_subject_textinput.text.strip().title()}\nwas added to the database.",
            )
            # Set the graph image
            self.subject_graph.source = self._generate_graph()
            # update the values for the spinner
            self.add_topic_subject_spinner.values = self.study_db.subjects

            return

        self._open_popup(
            "Subject already exists!",
            f"{self.add_subject_textinput.text.strip().title()}\nexists in the database!",
        )

    """
    Opens the pop up once you press the big "study" button. This popup will be saved as 
    self.study_popup which must be removed once this is finished.
    This function creates self.timer which is a clock timer that handles the stopwatch. This must be
    removed once the popup is destroyed.
    """

    def open_study_popup(self):
        popup = Factory.StudyPopup()
        popup.open()
        popup.ids.studying_now_label.text = f"Studying: {self.next_subject_to_study}"
        popup.ids.topic_studying_now.text = self.next_topic[0]
        popup.ids.est_time_label.text = (
            f"Total Estimated Time: {self.next_topic[1]} mins"
        )
        # bind the button
        popup.ids.finish_btn.bind(on_release=self.close_study_popup)

        # Now we start studying
        self.study_db.start_study_topic()

        # Now we schedule clock to set a timer
        self.raw_elapsed_time = 0
        print("Scheduling Clock")
        self.timer = Clock.schedule_interval(self.update_timer, 1)
        # Not the best code, couldn't be bothered to fix
        self.study_popup = popup  # Keep track of this popup

    """
    The callback for the clock; sets a timer which can be seen by the users. 
    This value is stored in seconds as the value self.raw_elapsed_time
    """

    def update_timer(self, *args):
        print("Updating things")
        self.raw_elapsed_time += 1
        hrs = int(self.raw_elapsed_time // 3600)
        mins = int(self.raw_elapsed_time // 60)
        secs = self.raw_elapsed_time - (hrs * 3600) - (mins * 60)
        self.study_popup.ids.elapsed_time_label.text = (
            f"{hrs:02d}:{mins:02d}:{secs:02d}"
        )

    """
        Closes the study popup and destroys any relevant global variables. Opens the Confidence Popup.
    """

    def close_study_popup(self, *args):
        self.timer.cancel()
        self.study_popup.dismiss()
        self.study_popup = None

        self.confidence_popup = Factory.ConfidencePopup()
        # Now initializing this
        self.confidence_popup.open()
        # Bind the button
        self.confidence_popup.ids.finalize_btn.bind(on_release=self.finalize_study)

    """
    Binder for the button in the confidence popup. This logic is crucial to understand. 
    1. Errors are handled and the study_db is used to finish the study. 
    2. The following is done:
        - The confidence popup is destroyed 
        - the day's study time is updated
        - a new subject to study and topic to study are picked
    """

    def finalize_study(self, *args):
        # First make sure the input is valid
        confidence = 0
        try:
            confidence = int(self.confidence_popup.ids.confidence_textinput.text)
            if confidence < 1 or confidence > 10:
                raise ValueError()
        except:
            self._open_popup(
                "Invalid Input",
                "Confidence must be a\nnumber between 1 and 10\n(inclusive)",
            )
            return

        # Issues have been handled, now to actually finish the study
        result = self.study_db.finish_study_topic(
            self.next_subject_to_study, self.next_topic[0], confidence
        )
        if result != 0:
            # Should Never occur ideally... If you are reading this comment in the future, good luck.
            self._open_popup(
                "Internal Error",
                "Some internal error occurred\n while processing this. Sorry.",
            )
            return
        # Now we need to do a few things before we finish
        self.study_db._update_today_study_time(
            int(self.raw_elapsed_time // 60) / 2
        )  # Dividing by 2 again because for some reason, it's doubling the study time?
        self._reset_update_topic()
        self.confidence_popup.dismiss()
        self.confidence_popup = None
        # Now we kinda gotta reset the entire home screen. TODO: For reusability, make this all a single function soon
        self._reset_home_page()
        self._open_popup("Complete", "You have successfully\ncompleted studying this.")

    """
        Convert minutes, integer to a human readable string of hours and minutes
        Eg. 250 mins -> 3 hrs, 10 mins
    """

    def _format_minutes(self, mins: int) -> str:
        hours = int(mins // 60)
        mins = int(mins - (hours * 60))
        if hours == 0:
            return str(mins) + " mins"
        elif hours == 1:
            return "1 hr, " + str(mins) + " mins"
        else:
            return str(hours) + " hrs, " + str(mins) + " mins"

    """ 
    Opens a custom, stylized generic alert popup, should be used in similar use cases to android's 
    Toast.
    """

    def _open_popup(self, title: str, message: str):
        my_popup = Factory.MyPopup(title=title)
        my_popup.ids.message.text = message
        my_popup.open()

    # Implement the best ATOI str -> int implementation in Python
    def myAtoi(self, s: str) -> int:
        # IDK how this works ngl
        return max(
            min(int(*re.findall("^[\+\-]?\d+", s.lstrip())), 2**31 - 1), -(2**31)
        )


class StudyPlanner(App):
    def build(self):
        return MyRoot()


# Register our fonts (otherwise kivy doesn't know it exists)
LabelBase.register(name="Apercu Mono", fn_regular="assets/ApercuMono.ttf")
# Start the app
studyPlanner = StudyPlanner()
studyPlanner.run()
root = MyRoot()
