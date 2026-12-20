
import requests
import time


class VersionFinder:
    BASE_URL = "https://search.maven.org/solrsearch/select"

    def __init__(self):
        self.cache = {}

    def get_versions(self, group, artifact, current_version):
        cache_key = (group, artifact)

        if cache_key in self.cache:
            cached_time, cached_result = self.cache[cache_key]
            if time.time() - cached_time < 3600:
                return cached_result

        params = {
            "q": f'g:"{group}" AND a:"{artifact}"',
            "core": "gav",
            "rows": 100,
            "wt": "json",
            "sort": "timestamp desc"
        }

        try:
            response = requests.get(
                self.BASE_URL,
                params=params,
                timeout=15
            )
            response.raise_for_status()

            data = response.json()
            documents = data.get("response", {}).get("docs", [])

            versions = [
                {
                    "version": item.get("v"),
                    "timestamp": item.get("timestamp"),
                    "packaging": item.get("p")
                }
                for item in documents
                if item.get("v")
            ]

            result = {
                "group": group,
                "artifact": artifact,
                "current_version": current_version,
                "latest_version": versions[0]["version"] if versions else None,
                "total_found": data.get("response", {}).get("numFound", 0),
                "versions": versions,
                "source": "Maven Central",
                "error": None
            }

            self.cache[cache_key] = (time.time(), result)
            return result

        except requests.RequestException as error:
            return {
                "group": group,
                "artifact": artifact,
                "current_version": current_version,
                "latest_version": None,
                "total_found": 0,
                "versions": [],
                "source": "Maven Central",
                "error": str(error)
            }

        except (ValueError, KeyError) as error:
            return {
                "group": group,
                "artifact": artifact,
                "current_version": current_version,
                "latest_version": None,
                "total_found": 0,
                "versions": [],
                "source": "Maven Central",
                "error": str(error)
            }
