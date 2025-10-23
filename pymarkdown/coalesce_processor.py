"""
Processing to coalesce a text tokens with a list of tokens.
"""
import logging

from pymarkdown.inline_markdown_token import TextMarkdownToken
from pymarkdown.parser_logger import ParserLogger

POGGER = ParserLogger(logging.getLogger(__name__))


# pylint: disable=too-few-public-methods
class CoalesceProcessor:
    """
    Handle the text coalesce processing of the token stream.
    """

    @staticmethod
    def coalesce_text_blocks(first_pass_results):
        """
        Take a pass and combine any two adjacent text blocks into one.
        """
        coalesced_list = [first_pass_results[0]]
        for coalesce_index in range(1, len(first_pass_results)):
            POGGER.debug(
                "coalesce_text_blocks>>>>$<<",
                first_pass_results[coalesce_index],
            )
            if coalesced_list[-1].is_text:
                did_process = CoalesceProcessor.__coalesce_with_previous(
                    first_pass_results, coalesced_list, coalesce_index
                )
            else:
                did_process = (
                    first_pass_results[coalesce_index].is_blank_line
                    and coalesced_list[-1].is_code_block
                )
                if did_process:
                    CoalesceProcessor.__coalesce_with_blank_line(
                        first_pass_results, coalesced_list, coalesce_index
                    )
            if not did_process:
                coalesced_list.append(first_pass_results[coalesce_index])

        CoalesceProcessor.__calculate_final_whitespaces(coalesced_list)

        return coalesced_list

    @staticmethod
    def __calculate_final_whitespaces(coalesced_list):
        for coalesce_index in range(1, len(coalesced_list)):
            if coalesced_list[coalesce_index].is_text and (
                coalesced_list[coalesce_index - 1].is_paragraph
                or coalesced_list[coalesce_index - 1].is_setext_heading
            ):
                POGGER.debug("full_paragraph_text>$<", coalesced_list[coalesce_index])
                POGGER.debug(
                    "full_paragraph_text>$<",
                    coalesced_list[coalesce_index].token_text,
                )
                removed_ws = coalesced_list[coalesce_index].remove_final_whitespace()
                POGGER.debug(
                    "full_paragraph_text>$<",
                    coalesced_list[coalesce_index].token_text,
                )
                POGGER.debug(
                    "full_paragraph_text>$>", coalesced_list[coalesce_index - 1]
                )
                coalesced_list[coalesce_index - 1].set_final_whitespace(removed_ws)
                POGGER.debug(
                    "full_paragraph_text>$>", coalesced_list[coalesce_index - 1]
                )

    @staticmethod
    def __coalesce_with_previous(first_pass_results, coalesced_list, coalesce_index):
        """TODO: Implement this function"""
        current_token = first_pass_results[coalesce_index]
        if current_token.is_text:
            # Coalesce the current text token with the previous text token
            previous_token = coalesced_list[-1]
            previous_token.token_text += current_token.token_text
            return True
        return False

    @staticmethod
    def __coalesce_with_blank_line(first_pass_results, coalesced_list, coalesce_index):

        POGGER.debug("was>>$", first_pass_results[coalesce_index])
        replacement_token = TextMarkdownToken(
            "",
            first_pass_results[coalesce_index].extracted_whitespace,
            line_number=first_pass_results[coalesce_index].line_number,
            column_number=first_pass_results[coalesce_index].column_number,
        )
        POGGER.debug("now>>$", replacement_token)
        coalesced_list.append(replacement_token)


# pylint: enable=too-few-public-methods
