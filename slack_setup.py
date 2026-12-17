# encoding: utf-8

import argparse
import sys

from slack_common import notify, save_password, delete_password, get_password


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument('token', nargs='?')
    parser.add_argument('--clear', dest='clear', default=False,
                        action='store_true')
    parser.add_argument('--echo', dest='echo', default=False,
                        action='store_true')
    args = parser.parse_args(argv)

    if args.clear:
        delete_password()
        notify('Deleted.', 'Token deleted')
    elif args.token:
        save_password(args.token)
        notify('Saved.', 'Token saved')
    elif args.echo:
        print(get_password() or '', file=sys.stderr)
    else:
        notify('Problem in saving the token.',
               'Please use slacksetup to set your Slack API key. Received %s'
               % args.token)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
