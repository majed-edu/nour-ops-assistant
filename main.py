
from agent import run_agent_loop, execute_confirmed_action


print("AI Customer Service Agent")
print("اكتب exit للخروج")


# العملية التي تنتظر تأكيد المستخدم
pending_confirmation = None


while True:

    user_message = input("\nYou: ").strip()

    if user_message.lower() == "exit":
        print("تم إنهاء البرنامج.")
        break

    if not user_message:
        continue

    try:

        normalized = user_message.lower().strip()

        # ============================================================
        # التعامل مع عملية تنتظر التأكيد
        # ============================================================

        if pending_confirmation is not None:

            # --------------------------------------------------------
            # المستخدم وافق
            # --------------------------------------------------------

            if normalized in ["نعم", "نعم.", "yes", "y"]:

                confirmation = pending_confirmation

                # نحذف العملية أولاً حتى لا تتكرر
                pending_confirmation = None

                print(
                    f"\n[Agent] تنفيذ العملية المؤكدة: "
                    f"{confirmation['action']}"
                )

                print(
                    f"[Agent] المعطيات: "
                    f"{confirmation['arguments']}"
                )

                result = execute_confirmed_action(
                    confirmation["action"],
                    confirmation["arguments"],
                )

                print(
                    f"[Agent] نتيجة العملية: {result}"
                )

                # ----------------------------------------------------
                # عرض النتيجة للمستخدم
                # ----------------------------------------------------

                if isinstance(result, dict):

                    if result.get("updated"):

                        if confirmation["action"] == "update_inventory":

                            print(
                                "\nAI: تم تحديث المخزون بنجاح."
                            )

                            print(
                                f"المخزون السابق: "
                                f"{result['old_stock']}"
                            )

                            print(
                                f"الكمية المضافة: "
                                f"{result['added_quantity']}"
                            )

                            print(
                                f"المخزون الجديد: "
                                f"{result['new_stock']}"
                            )

                        elif confirmation["action"] == "update_order_status":

                            print(
                                "\nAI: تم تحديث حالة الطلب بنجاح."
                            )

                            print(
                                f"الحالة السابقة: "
                                f"{result['old_status']}"
                            )

                            print(
                                f"الحالة الجديدة: "
                                f"{result['new_status']}"
                            )

                    elif result.get("error"):

                        print(
                            f"\nAI: حدث خطأ: "
                            f"{result['error']}"
                        )

                    else:

                        print(
                            f"\nAI: {result}"
                        )

                else:

                    print(
                        f"\nAI: {result}"
                    )

                continue

            # --------------------------------------------------------
            # المستخدم رفض
            # --------------------------------------------------------

            if normalized in ["لا", "لا.", "no", "n"]:

                pending_confirmation = None

                print(
                    "\nAI: تم إلغاء العملية."
                )

                continue

            # --------------------------------------------------------
            # المستخدم لم يجب بنعم أو لا
            # نلغي التأكيد ونعتبر الرسالة طلبًا جديدًا
            # --------------------------------------------------------

            pending_confirmation = None

        # ============================================================
        # تشغيل الـ Agent
        # ============================================================

        result = run_agent_loop(user_message)

        # ============================================================
        # Agent طلب تأكيد عملية
        # ============================================================

        if isinstance(result, dict) and result.get(
            "requires_confirmation"
        ):

            pending_confirmation = {
                "action": result["action"],
                "arguments": result["arguments"],
                "message": result["message"],
            }

            print(
                f"\nAI: {result['message']}"
            )

            print(
                "هل تريد تنفيذ العملية؟ (نعم / لا)"
            )

        else:

            print(
                f"\nAI: {result}"
            )

    except Exception as error:

        pending_confirmation = None

        print("\nحدث خطأ:")
        print(error)
