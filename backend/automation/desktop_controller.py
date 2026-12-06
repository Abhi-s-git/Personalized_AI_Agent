import json
import subprocess

from difflib import SequenceMatcher


class DesktopController:

    def __init__(self):

        self.applications = {}

        self.refresh_applications()

        print("Desktop controller initialized!")


    def refresh_applications(self):

        print("Discovering Windows applications...")

        try:

            result = subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    (
                        "[Console]::OutputEncoding = "
                        "[System.Text.Encoding]::UTF8; "
                        "Get-StartApps | "
                        "Select-Object Name, AppID | "
                        "ConvertTo-Json -Compress"
                    )
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
                check=True
            )

            output = result.stdout.strip()

            if not output:
                raise RuntimeError("No applications discovered.")

            apps = json.loads(output)

            if isinstance(apps, dict):
                apps = [apps]

            discovered = {}

            for app in apps:

                name = app.get("Name")
                app_id = app.get("AppID")

                if name and app_id:

                    discovered[name.lower()] = {
                        "name": name,
                        "app_id": app_id
                    }

            self.applications = discovered

            print(
                f"Discovered {len(self.applications)} "
                "Windows applications."
            )

            return {
                "status": "success",
                "count": len(self.applications)
            }

        except Exception as error:

            print("Application discovery error:", error)

            return {
                "status": "error",
                "message": str(error)
            }


    def find_application(self, application):

        query = application.lower().strip()

        if not query:
            return None

        # Exact match
        if query in self.applications:

            return self.applications[query]

        # Partial match
        matches = [
            app
            for name, app in self.applications.items()
            if query in name
        ]

        if len(matches) == 1:

            return matches[0]

        if len(matches) > 1:

            return {
                "ambiguous": True,
                "matches": [
                    app["name"] for app in matches[:10]
                ]
            }

        # Fuzzy matching
        scored = sorted(
            [
                (
                    SequenceMatcher(
                        None,
                        query,
                        name
                    ).ratio(),
                    app
                )
                for name, app in self.applications.items()
            ],
            key=lambda item: item[0],
            reverse=True
        )

        if scored and scored[0][0] >= 0.80:

            return {
                "ambiguous": True,
                "matches": [
                    app["name"]
                    for score, app in scored[:3]
                    if score >= 0.80
                ]
            }

        return None


    def open_application(self, application: str):

        app = self.find_application(application)

        # Refresh if the application was not found
        if app is None:

            self.refresh_applications()

            app = self.find_application(application)

        if app is None:

            return {
                "status": "error",
                "message": (
                    f"Application '{application}' was not found."
                )
            }

        if app.get("ambiguous"):

            return {
                "status": "confirmation_required",
                "message": "Please specify the application.",
                "matches": app["matches"]
            }

        try:

            subprocess.Popen(
                [
                    "explorer.exe",
                    f"shell:AppsFolder\\{app['app_id']}"
                ],
                shell=False
            )

            return {
                "status": "success",
                "application": app["name"],
                "message": (
                    "Application launch requested successfully."
                )
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }


    def list_applications(self):

        return sorted(
            app["name"]
            for app in self.applications.values()
        )