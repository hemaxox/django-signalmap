from django.core.management.base import BaseCommand, CommandError

from django_signalmap.discovery import discover_bindings
from django_signalmap.formatting import format_bindings


class Command(BaseCommand):
    help = "List live Django signal receivers, senders, and source locations."

    def add_arguments(self, parser):
        parser.add_argument(
            "--format",
            dest="output_format",
            choices=("text", "json"),
            default="text",
            help="Output format. Defaults to text.",
        )
        parser.add_argument(
            "--signal",
            dest="signal_filter",
            help="Only include signals whose name contains this value.",
        )
        parser.add_argument(
            "--sender",
            dest="sender_filter",
            help="Only include receivers whose sender label contains this value.",
        )
        parser.add_argument(
            "--hide-django",
            action="store_true",
            help="Hide receivers defined in Django itself.",
        )

    def handle(self, *args, **options):
        output_format = options["output_format"]
        if output_format not in {"text", "json"}:
            raise CommandError("Format must be 'text' or 'json'.")

        bindings = discover_bindings(
            signal_filter=options.get("signal_filter"),
            sender_filter=options.get("sender_filter"),
            hide_django=options.get("hide_django", False),
        )
        self.stdout.write(format_bindings(bindings, output_format), ending="")
