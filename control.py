from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from common import w
import json, re, uuid

client = w.DaprWorkflowClient(host="127.0.0.1", port="15101")


class Control(BaseHTTPRequestHandler):
    def reply(self, obj, status=200):
        payload = json.dumps(obj, default=str).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if not re.fullmatch("/[A-Za-z0-9_-]+", self.path):
            return self.reply({}, 404)
        state = client.get_workflow_state(self.path[1:])
        return self.reply(state.to_json() if state else {}, 200 if state else 404)

    def do_POST(self):
        if (
            self.headers.get("Origin")
            or self.headers.get("Content-Type") != "application/json"
        ):
            return self.reply({}, 403)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 16384:
                raise ValueError("body")
            x = json.loads(self.rfile.read(size))
            if self.path == "/start":
                ref = client.schedule_new_workflow(
                    "Mission", input=x, instance_id="mission-" + uuid.uuid4().hex[:10]
                )
            else:
                _, ref, action = self.path.split("/")
                if not re.fullmatch("mission-[a-f0-9]{10}", ref):
                    raise ValueError("invalid id")
                if action == "go-no-go":
                    if x["decision"] not in ["go", "no-go"]:
                        raise ValueError("decision")
                    client.raise_workflow_event(ref, action, data=x)
                elif action == "rerun":
                    ref = client.rerun_workflow_from_event(
                        ref,
                        int(x["eventId"]),
                        new_instance_id="mission-" + uuid.uuid4().hex[:10],
                    )
                else:
                    {
                        "pause": client.pause_workflow,
                        "resume": client.resume_workflow,
                        "terminate": client.terminate_workflow,
                        "purge": client.purge_workflow,
                    }[action](ref)
            self.reply(
                dict(instanceId=ref, statusUrl="http://127.0.0.1:18088/" + ref), 202
            )
        except Exception as exc:
            self.reply(dict(error=str(exc)), 400)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 18088), Control).serve_forever()
