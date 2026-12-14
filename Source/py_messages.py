class MessageHandler:
    verbosity_map = {
        "minimum": 0,
        "silent": 0,
        "normal": 10,
        "verbose": 20,
        "debugging": 30,
        "verbose_debugging": 40,
        "maximum": float("inf"),
    }

    # Class methods to translate verbosities <-> numbers
    def verb_num(verbosity):
        if verbosity in MessageHandler.verbosity_map:
            return MessageHandler.verbosity_map[verbosity]
        else:
            print(f'Invalid verbosity "{verbosity}"; using "normal".')
            return MessageHandler.verbosity_map["normal"]

    def num_verb(num):
        for key in MessageHandler.verbosity_map:
            if num == MessageHandler.verbosity_map[key]:
                return key
        print(f"Can't find name for verbosity number {num}; using 'normal'.")
        return "normal"

    def __init__(self, verbosity="normal"):
        self.current_verbosity = MessageHandler.verb_num(verbosity)

    def set_verbosity(self, verbosity):
        self.current_verbosity = MessageHandler.verb_num(verbosity)

    def verbosity(self, numeric=False):
        if numeric:
            return self.current_verbosity
        else:
            return MessageHandler.num_verb(self.current_verbosity)

    def quash_msg(self, msg_verb):
        return (
            False
            if self.current_verbosity >= MessageHandler.verb_num(msg_verb)
            else True
        )

    def msg(self, to_print):
        self.msg_common("normal", to_print)

    def vmsg(self, to_print):
        self.msg_common("verbose", to_print)

    def dmsg(self, to_print):
        self.msg_common("debugging", to_print)

    def vdmsg(self, to_print):
        self.msg_common("verbose_debugging", to_print)

    def msg_common(self, verb, to_print):
        if self.quash_msg(verb):
            return None
        print(to_print)
        return None
