"""Upload › Alamy from end to end, against an FTP server on this computer that is laid out like Alamy's (needs pyftpdlib):
genres and icons, making designs, sending the pairs, stopping between a JPG and its EPS, and what is said when something is wrong."""
import logging
import os
import sys
import tempfile
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def serve(home, no_tls=b"500"):
    from pyftpdlib.authorizers import DummyAuthorizer
    from pyftpdlib.handlers import FTPHandler
    from pyftpdlib.servers import ThreadedFTPServer
    logging.basicConfig(level=logging.CRITICAL)

    class H(FTPHandler):
        def pre_process_command(self, line, cmd, arg):
            if cmd == "AUTH":
                return self.respond(no_tls.decode() + " no encryption here")
            return super().pre_process_command(line, cmd, arg)
    H.authorizer = DummyAuthorizer()
    H.authorizer.add_user("me@example.com", "right", home, perm="elradfmwMT")
    s = ThreadedFTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.address[1]


def main():
    tmp = tempfile.mkdtemp()
    os.environ["XDG_CONFIG_HOME"] = os.environ["APPDATA"] = os.path.join(tmp, "conf")
    from vsg import alamy, batch, makeproc, params, uploader
    uploader._KR[:] = [None]                                                  # no keychain: not the user's own logins
    bad = []

    def check(ok, what):
        print(("ok      " if ok else "FAILED  ") + what, flush=True)
        ok or bad.append(what)

    # genres
    every = alamy.mix(None)
    check(every and not any(batch.is_icon(*k) for k in every), "icons are skipped")
    check(any(batch.is_icon(*k) for k in alamy.mix(None, False)), "icons come along when they are asked for")
    check(alamy.mix(["Icon sets"]) == {}, "only icons, and icons skipped: nothing")
    g = "Retro 3D & dither" + alamy.SIGN + "Toy bricks"
    m = alamy.mix([g, "Botanical"])
    check(abs(sum(w for (c, _s), w in m.items() if c == "Botanical") - sum(w for (c, _s), w in m.items() if c != "Botanical")) < 1e-6, "every genre comes up equally often")
    check(all(c == "Botanical" or s.startswith(("brick", "toy")) for c, s in m), "a group holds only its own styles")
    G = [x for _h, L in alamy.genres() for _c, _n, S in L for x, _k in S]
    check(alamy.tidy(G) == [c for c in batch.CATEGORIES if any(x.startswith(c + alamy.SIGN) for x in G)], "all groups of a category are the category")
    check(alamy.settled({"n": "x", "genres": ["Gone"], "source": "?"}) == alamy.DEFAULTS, "choices that make no sense are put right")

    # the connection
    home, out = os.path.join(tmp, "ftp"), os.path.join(tmp, "out")
    for d in ("Vectors", "Stock"):
        os.makedirs(os.path.join(home, d))
    os.makedirs(out)
    port = serve(home, b"530")
    login = lambda word, p=port: uploader.save_login("alamy", "me@example.com", word, "127.0.0.1", p)
    check("email and password first" in alamy.check_login()[1], "no login yet: it says so")
    login("wrong")
    check("didn't accept" in alamy.check_login()[1], "a wrong password: it says so")
    login("right")
    check(alamy.check_login()[0], "a server that says no to encryption with 530 is no wrong password")
    check("encrypted" in alamy.check_login(True)[1], "encrypted only: it says why not")
    empty = os.path.join(tmp, "empty")
    os.makedirs(os.path.join(empty, "Stock"))
    login("right", serve(empty))
    ok, text = alamy.check_login()
    check(not ok and "Vectors" in text and "Stock" in text, "no Vectors folder: it says so")
    login("right", 1)
    check("can't be reached" in alamy.check_login()[1], "no server: it says so")
    login("right")

    # making and sending
    def make(n, cats, progress, stop):
        return makeproc.run(dict(count=n, mood="random", fmt="eps", out_root=out, embed_xmp=True, seed=5, check_history=False, season=None, sites=["alamy"],
                                 rp_dict=params.RenderParams().to_dict(), split_icons=False, swatches=False, formats=None, mix=False, cats=cats, rand_size=False), progress, stop)

    def run(upload=True, **c):
        j = alamy.Job({"genres": ["Botanical", "Eco & green energy"], **c}, out, make, upload)
        j.start()
        return j

    there = lambda: sorted(os.listdir(os.path.join(home, "Vectors")))
    j = run(False, n=3)
    j.join()
    check(j.state["stage"] == "done" and j.state["made"] == 3 and not there(), f"make only: 3 designs, nothing sent ({j.state['text']})")
    check(len(alamy.unsent(out)) == 3 and not alamy.unsent(out, ["Kids"]), "the ones already made are found by genre")
    j = run(n=2, source="made")
    j.join()
    T = there()
    check(j.state["stage"] == "done" and len(T) == 4 and {t[:-4] for t in T if t.endswith(".eps")} == {t[:-4] for t in T if t.endswith(".jpg")}, f"two pairs arrive in Vectors ({j.state['text']})")
    data = open(os.path.join(home, "Vectors", next(t for t in T if t.endswith(".jpg"))), "rb").read(200000)
    check(b"Photoshop 3.0" in data and data.count(b"\x1c\x02\x19") >= 5 and b"\x1c\x02\x78" in data, "the JPG carries caption and tags as IPTC")
    check(os.path.isfile(j.state["csv"]), "the list with supertags is there")
    j = run(n=2, source="both")
    j.join()
    check(j.state["sent"] == 2 and j.state["made"] == 1 and len(there()) == 8, f"already made first, then new ones ({j.state['text']})")
    j = run(n=5, source="made")
    j.join()
    check(j.state["stage"] == "error" and len(there()) == 8, "nothing goes twice")

    # an upload that stopped between a JPG and its EPS
    j = run(False, n=1)
    j.join()
    _f, _r, (jpg, eps) = alamy.unsent(out)[0]
    uploader._record("alamy", uploader.file_sha256(jpg), jpg, flush=True)
    todo, _sent = uploader.Uploader("", ["alamy"], files_by_site={"alamy": [jpg, eps]}).plan("alamy")
    check(set(todo) == {jpg, eps}, "the EPS doesn't go without its JPG")
    open(os.path.join(home, "Vectors", os.path.basename(jpg)), "wb").close()
    j = run(n=1, source="made")
    j.join()
    check(j.state["stage"] == "done" and not alamy.unsent(out), f"a file that is there already is counted as sent ({j.state['text']})")
    j = run(n=6)
    time.sleep(1.5)
    j.stop()
    j.join(60)
    check(not j.is_alive() and j.state["stage"] == "stopped", "Stop stops the making")
    print("ok" if not bad else f"{len(bad)} problems")
    os._exit(1 if bad else 0)


if __name__ == "__main__":
    main()
