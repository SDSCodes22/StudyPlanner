import sqlite3
from typing import List
import time

# to me in the future, I'm committed to writing "self documenting" code


class StudyDatabase:
    def __init__(self, db_path="test_database.db"):
        """
        Establishes a connection with the database and creates a base "subjects" table.
        The 'subjects' table has the following rows:
        - subject - The subject of query. Acts as a primary key.
        - confidence - The mean confidence in that subject, from 1 - 10.
        - last_studied - The time from the epoch (rounded to int) when the subject was last studied
        """
        self.db_path = db_path
        conn = sqlite3.connect(self.db_path)
        # Create a base table with all of the subject
        cursor = conn.cursor()
        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS subjects (
            subject TEXT PRIMARY KEY,
            confidence INTEGER,
            last_studied INTEGER
        )
        """
        )
        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS study_time_db (
            date INTEGER PRIMARY KEY,
            study_time INTEGER
        )
        """
        )
        conn.commit()
        conn.close()

        # Now let us use some of our functions
        self.subjects = self.get_subjects()
        self.study_start_time = 0

        # Update the subjects
        for i in self.subjects:
            self._update_subject(i)

    def get_subjects(self) -> List[str]:
        # Establish a connection
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        # Fetch
        cursor.execute("SELECT subject FROM subjects")
        raw_data = cursor.fetchall()

        conn.close()

        return [i[0] for i in raw_data]  # reshape from 2D to 1D

    def add_subject(self, subject_name) -> int:
        """
        Adds a subject column to the main, subject database and also creates a new database
        for the particular subject.

        Returns:
        0 - Success
        1 - Failure, that subject already exists
        """
        # Check if the subject already exists
        if subject_name in self.get_subjects():
            return 1

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            f"""CREATE TABLE IF NOT EXISTS 
        {subject_name} (
            topic TEXT PRIMARY KEY,
            last_studied INTEGER,
            confidence INTEGER,
            est_study_time INTEGER
        )"""
        )

        cursor.execute(
            """
        INSERT INTO subjects (subject, confidence, last_studied)
        VALUES (?, 10, ?) 
        """,  # Value of 10 for confidence so that we probably won't study the subject until it's been updated and a topic has been added
            (subject_name, int(time.time() // 86400)),
        )

        conn.commit()
        conn.close()

        # We need to change self.subjects
        self.subjects = self.get_subjects()
        return 0

    def add_topic(self, subject, topic_name, confidence=0, est_study_time=25) -> int:
        """
        Adds a topic to the relevant subject's table.
        Returns:
        0 - Success
        1 - Failure, That topic already exists or the subject doesn't exist
        """
        if subject not in self.subjects:
            return 1
        # Check if the topic already exists
        if topic_name in self.get_topics(subject):
            return 1

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # We need to just insert a new row into the relevant subject
        cursor.execute(
            f"""
            INSERT INTO {subject} (topic, last_studied, confidence, est_study_time)
            VALUES (?, ?, ?, ?)
        """,
            (topic_name, int(time.time() // 86400), confidence, est_study_time),
        )

        conn.commit()
        conn.close()

        # We should also update the db
        self._update_subject(subject)
        return 0

    def get_topics(self, subject):
        """
        Returns all the topics in a given subject
        """
        # Establish a connection
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        # Fetch
        cursor.execute(f"SELECT topic FROM {subject}")
        raw_data = cursor.fetchall()

        conn.close()

        return [i[0] for i in raw_data]  # reshape from 2D to 1D

    def start_study_topic(self):
        self.study_start_time = time.time()

    def finish_study_topic(self, subject: str, topic: str, confidence: int) -> int:
        """
        Update a certain topic so that it has a new confidence, estimated study time and time studied

        Arguments:
            - subject = the subject the topic belongs in
            - topic = the name of the topic studied
            - confidence = the new confidence after studying that topic
        Returns:
            0 - Success
            1 - the topic does not exist
            2 - the subject does not exist
            3 - you have not started studying a topic
        """
        if self.study_start_time == 0:
            return 3
        if subject not in self.subjects:
            return 2
        if topic not in self.get_topics(subject):
            return 1
        # Possible errors have been dealt with, we  can continue
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            f"""
        UPDATE {subject}
        SET last_studied=?,
        confidence=?,
        est_study_time=?
        WHERE topic = ?
        """,
            (
                int(time.time() // 86400),
                confidence,
                (time.time() - self.study_start_time) // 60,
                topic,
            ),
        )

        conn.commit()
        conn.close()

        # We need to update the confidence of the subject
        self._update_subject(subject)
        # We need to update how long we studied today
        self._update_today_study_time(int((time.time() - self.study_start_time) // 60))
        # Now reset the start time to 0
        self.study_start_time = 0
        return 0

    def get_topic_details(self, subject: str, topic: str) -> dict:
        """
        Retrieve the following information from a topic in a fancy dictionary format:
        - Topic - name of the topic
        - Last Studied - A timestamp in days from the Epoch when this topic was last studied
        - Confidence - Self rated confidence from 1 - 10
        - Estimated_Study_Time - in minutes

        Returns [] if the topic or subject is not in the database
        """
        if subject not in self.subjects:
            return {}
        if topic not in self.get_topics(subject):
            return {}

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            f"""
        SELECT * FROM ? WHERE topic = ?
        """,
            (subject, topic),
        )

        row = cursor.fetchone()

        # format in a dict
        output = {
            "Topic": row[0],
            "Last Studied": row[1],
            "Confidence": row[2],
            "Estimated_Study_Time": row[3],
        }

        conn.close()
        return output

    def get_subject_details(self, subject: str) -> list:
        """
        Retrieve the following information from a subject in a fancy dictionary format:
        - Subject - name of the subject
        - Last Studied - A timestamp in days from the Epoch when this topic was last studied
        - Confidence - Self rated confidence from 1 - 10

        Returns [] if the subject is not in the database
        """
        if subject not in self.subjects:
            return []

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            f"""
        SELECT * FROM subjects WHERE subject = ?
        """,
            (subject,),
        )

        row = cursor.fetchone()

        # format in a dict
        output = {
            "Subject": row[0],
            "Confidence": row[1],
            "Last Studied": row[2],
        }
        conn.close()
        return output

    def next_subject_to_study(self) -> str:
        """
        Returns the next subject to study, based on the confidence and when it was last studied
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
        SELECT subject
        FROM subjects
        ORDER BY confidence ASC, last_studied ASC
        LIMIT 1;
        """
        )

        result = cursor.fetchone()
        conn.close()
        return (
            result[0] if result != None else "No subjects"
        )  # Otherwise it'll return a tuple

    def _update_subject(self, subject: str) -> int:
        """
        Updates the subject's confidence based on the mean confidence of all its topics

        Returns:
        - Success - 0
        - Failure - 1
        """
        if subject not in self.subjects:
            return 1

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(f"SELECT confidence FROM {subject}")
        result = cursor.fetchall()
        result = [i[0] for i in result]
        # We have to find the mean confidence, so we need to search
        total = 0
        for i in result:
            try:
                total += int(i)
            except:
                total += 0  # Some issue when I was modifying the database externally
        mean = total // len(result)
        print("Mean Confidence is", mean)
        cursor.execute(
            f"""
        UPDATE subjects SET confidence = ?, last_studied = ? WHERE subject = ?
        """,
            (mean, time.time() // 86400, subject),
        )

        conn.commit()
        conn.close()
        return 0

    def next_topic_to_study(self, subject: str) -> (str, int):
        """
        Returns the next topic to study, based on the confidence and when it was last studied

        Returns:
            Success = (The name of the topic to study, estimated study time)
            Failure = None
        """
        if subject not in self.subjects:
            return None
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            f"""
        SELECT topic, est_study_time
        FROM {subject}
        ORDER BY confidence ASC, last_studied ASC
        LIMIT 1;
        """
        )

        result = cursor.fetchone()
        conn.close()  # This is why we need to store the fetchone to a variable
        return result

    def _update_today_study_time(self, mins: int):
        """
        Add mins mins to today's study time
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        print(f"Received {mins} mins to add to today's study time")
        date_today = int(time.time() // 86400)
        print(f"Date today: {date_today}")
        cursor.execute(
            """
        INSERT OR REPLACE INTO study_time_db (date, study_time)
        VALUES (?, COALESCE((SELECT study_time FROM study_time_db WHERE date = ?), 0) + ?);
        """,
            (date_today, date_today, mins),
        )

        conn.commit()
        conn.close()

    def get_today_study_time(self) -> int:
        """
        Get in minutes, how long we studied today
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        date_today = int(time.time() // 86400)
        cursor.execute(
            "SELECT COALESCE((SELECT study_time FROM study_time_db WHERE date = ?), 0)",
            (date_today,),
        )
        result = cursor.fetchone()
        print("Studied today: ", result[0] if result is not None else 0)
        return result[0] if result is not None else 0


if __name__ == "__main__":
    # Just run a few tests
    studyDatabase = StudyDatabase(db_path="database_2nd_year_exams.db")
    # add a subject
    studyDatabase.add_subject("Geo_Sea_FEED_Systems_Exam_Oct_2023")
    # Add a topic
    studyDatabase.add_topic(
        "Geo_Sea_FEED_Systems_Exam_Oct_2023", "Beach Feed System", confidence=4
    )
    # Study a topic
    # studyDatabase.start_study_topic()
    print("Studying...")
    # time.sleep(10)
    # result = studyDatabase.finish_study_topic("Business", "Types of Enonomies", 4)
    # What subject should we study next?
    # ext_subject = studyDatabase.next_subject_to_study()
    # Which topic in that study would be suitable
    # next_topic, topic_study_time = studyDatabase.next_topic_to_study(next_subject)
    print("Subjects:", studyDatabase.get_subjects())
    # rint("Topics in Maths:", studyDatabase.get_topics("Maths"))
    # print("Study result:", result)
    # print(
    #    f"We should study {next_subject} next. In {next_subject}, we should study {next_topic} and that will take about {topic_study_time} minutes."
    # )
