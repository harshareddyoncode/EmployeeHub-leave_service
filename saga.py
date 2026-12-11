
def create_leave(employee_data):
    print("Step 1: Creating leave request")

    leave_record = {
        "employee_id": employee_data["employee_id"],
        "leave_days": employee_data["leave_days"],
        "status": "APPROVED"
    }

    return leave_record


def update_attendance(employee_data):
    print("Step 2: Updating attendance")

    attendance_record = {
        "employee_id": employee_data["employee_id"],
        "leave_days": employee_data["leave_days"],
        "status": "UPDATED"
    }

    return attendance_record


def send_notification(employee_data):
    print("Step 3: Sending leave confirmation")

    notification = {
        "employee_id": employee_data["employee_id"],
        "message": "Leave application successful"
    }

    return notification




def execute_leave_saga(employee_data):

    leave_created = False
    attendance_updated = False

    try:
        # Step 1: Create leave
        leave_record = create_leave(employee_data)
        leave_created = True

        # Step 2: Update attendance
        attendance_record = update_attendance(employee_data)
        attendance_updated = True

        # Step 3: Send notification
        notification = send_notification(employee_data)

        return {
            "message": "Saga completed successfully",
            "leave": leave_record,
            "attendance": attendance_record,
            "notification": notification
        }

    except Exception as error:
        print("Saga failed:", error)

        # Compensating actions in reverse order
        if attendance_updated:
            rollback_attendance(employee_data)

        if leave_created:
            cancel_leave(employee_data)

        return {
            "message": "Saga failed and compensation executed",
            "error": str(error)
        }



def cancel_leave(employee_data):
    print("Compensation: Cancelling leave request")

    return {
        "employee_id": employee_data["employee_id"],
        "status": "CANCELLED"
    }


def rollback_attendance(employee_data):
    print("Compensation: Reverting attendance update")

    return {
        "employee_id": employee_data["employee_id"],
        "status": "RESTORED"
    }
