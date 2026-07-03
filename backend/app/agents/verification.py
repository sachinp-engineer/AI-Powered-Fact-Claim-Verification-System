import re
import string

from app.models.schemas import EvidenceItem, VerdictLabel


class VerificationAgent:
    def __init__(self) -> None:
        self.stopwords = {
            'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours', 'yourself', 'yourselves',
            'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself', 'it', 'its', 'itself', 'they', 'them', 'their',
            'theirs', 'themselves', 'what', 'which', 'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'is', 'are',
            'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an',
            'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about',
            'against', 'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up',
            'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when',
            'where', 'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor',
            'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 'will', 'just', 'don', 'should',
            'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain', 'aren', 'couldn', 'didn', 'doesn', 'hadn', 'hasn', 'haven',
            'isn', 'ma', 'mightn', 'mustn', 'needn', 'shan', 'shouldn', 'wasn', 'weren', 'won', 'wouldn'
        }

    def _normalize_text(self, text: str) -> str:
        """Convert to lowercase and remove punctuation."""
        text = text.lower()
        text = text.translate(str.maketrans('', '', string.punctuation))
        return text

    def _extract_keywords(self, claim: str) -> list[str]:
        """Extract meaningful keywords from claim."""
        normalized = self._normalize_text(claim)
        words = re.findall(r'\b\w{3,}\b', normalized)  # Words of 3+ characters
        keywords = [w for w in words if w not in self.stopwords]
        return keywords

    def _detect_negation(self, text: str) -> bool:
        """Check for negation words that might contradict the claim."""
        negation_words = {
            'not', 'no', 'incorrect', 'false', 'myth', 'busted', 'debunked',
            'wrong', 'fake', 'hoax', 'misinformation', 'untrue', 'denied',
            'refuted', 'disproved', 'rejected', 'never', 'didnt', 'doesnt',
            'isnt', 'wasnt', 'arent', 'werent', 'havent', 'hasnt', 'hadnt'
        }
        words = set(re.findall(r'\b\w+\b', text.lower()))
        return bool(words & negation_words)

    def _extract_key_components(self, claim: str) -> dict:
        """Extract subject, action, and context from claim."""
        normalized = self._normalize_text(claim)
        words = [w for w in re.findall(r'\b\w{3,}\b', normalized) if w not in self.stopwords]

        # Identify key components
        subject = None
        action = None
        context = []

        # Look for action verbs first
        action_verbs = {'won', 'beat', 'defeated', 'conquered', 'achieved', 'became', 'is', 'was', 'are', 'were', 'lost', 'failed'}
        for word in words:
            if word in action_verbs:
                action = word
                break

        # If no action found, check for "won" specifically (might be filtered as stopword)
        if not action and 'won' in normalized:
            action = 'won'

        # Find subject (usually the word before action, or first noun-like word)
        if action and action in normalized:
            # Get words before action
            action_index = words.index(action) if action in words else -1
            if action_index > 0:
                subject = words[action_index - 1]
            else:
                # Fallback: first long word
                subject = next((w for w in words if len(w) > 4), words[0] if words else None)
        else:
            # No action found, assume first word is subject
            subject = words[0] if words else None

        # Context: remaining words
        context_words = [w for w in words if w not in {subject, action}]
        context = context_words[:4]  # Limit context

        return {
            'subject': subject,
            'action': action,
            'context': context,
            'all_keywords': words
        }

    def _check_semantic_match(self, claim_components: dict, evidence_text: str) -> dict:
        """Check if evidence semantically supports, contradicts, or is neutral to claim."""
        evidence_lower = evidence_text.lower()

        subject = claim_components['subject']
        action = claim_components['action']
        context = claim_components['context']
        claim_normalized = self._normalize_text(' '.join(claim_components['all_keywords']))  # Reconstruct normalized claim

        # Check for clear subject-based support patterns first
        if subject and (action == 'won' or 'won' in claim_normalized):
            subject_support_patterns = [
                rf'\b{re.escape(subject)}\b\s+(?:won|defeated|beat|triumphed|was\s+champion|was\s+winner|is\s+champion|is\s+winner)',
                rf'\b(?:won|defeated|beat|triumphed)\b\s+\b{re.escape(subject)}\b',
                rf'\b{re.escape(subject)}\b\s+(?:was|is)\s+(?:crowned|declared)\s+(?:winner|champion)',
            ]
            for pattern in subject_support_patterns:
                if re.search(pattern, evidence_lower, re.IGNORECASE):
                    return {'match_type': 'supports', 'strength': 0.95}

            # Avoid marking as contradiction when alternative participants are referenced
            # in context of the same event (e.g. India vs Sri Lanka final). Only direct
            # refutation of subject should count.
            direct_contradiction_phrases = [
                rf"\b{re.escape(subject)}\b\s+(?:did not|didn't|was not|wasn't|lost|failed)\s+(?:to win|to beat|to defeat)?",
                rf"\b{re.escape(subject)}\b\s+(?:was|is)\s+(?:not\s+)?(?:winner|champion)",
            ]
            for pattern in direct_contradiction_phrases:
                if re.search(pattern, evidence_lower, re.IGNORECASE):
                    return {'match_type': 'contradicts', 'strength': 0.9}

        # Check for explicit contradiction patterns
        contradiction_found = False
        if subject:
            contradiction_patterns = [
                f"{subject} did not {action or 'win'}",
                f"{subject} does not {action or 'win'}",
                f"{subject} never {action or 'win'}",
                f"{subject} lost",
                f"{subject} was defeated",
                f"{subject} failed to {action or 'win'}",
                f"not {subject}",
                f"{action or 'win'} by someone else" if action else "won by someone else"
            ]

            for pattern in contradiction_patterns:
                if pattern in evidence_lower:
                    contradiction_found = True
                    break

        # Check for alternative winner mentioned
        if not contradiction_found and subject and action:
            # Look for other countries/teams that won
            alternative_winners = []
            for country in ['india', 'australia', 'england', 'south africa', 'pakistan', 'sri lanka', 'new zealand', 'west indies', 'bangladesh', 'zimbabwe']:
                if country in evidence_lower and country != subject.lower():
                    # Check if this country is associated with winning anywhere in the text
                    # Look for patterns like "country won", "country defeated", etc.
                    win_patterns = [
                        f"{country} won",
                        f"{country} defeated",
                        f"{country} beat",
                        f"{country} victory",
                        f"{country} champion",
                        f"{country} winner",
                        f"{country} triumph"
                    ]
                    if any(pattern in evidence_lower for pattern in win_patterns):
                        alternative_winners.append(country)

            if alternative_winners:
                contradiction_found = True

        if contradiction_found:
            return {'match_type': 'contradicts', 'strength': 0.9}

        # Check for negation in evidence near claim keywords
        if self._detect_negation(evidence_text):
            claim_keywords = claim_components['all_keywords']
            keyword_matches = sum(1 for kw in claim_keywords if kw in evidence_lower)
            if keyword_matches >= len(claim_keywords) * 0.5:  # 50% keyword overlap with negation
                return {'match_type': 'contradicts', 'strength': 0.8}

        # Check for strong support indicators
        support_indicators = ['confirmed', 'proved', 'verified', 'true', 'fact', 'official', 'winner', 'champion']
        support_found = any(indicator in evidence_lower for indicator in support_indicators)

        if support_found:
            claim_keywords = claim_components['all_keywords']
            keyword_matches = sum(1 for kw in claim_keywords if kw in evidence_lower)
            if keyword_matches >= len(claim_keywords) * 0.6:  # 60% keyword overlap with support
                return {'match_type': 'supports', 'strength': 0.85}

        # Default keyword-based matching with stricter threshold
        claim_keywords = claim_components['all_keywords']
        matched_keywords = [kw for kw in claim_keywords if kw in evidence_lower]
        match_ratio = len(matched_keywords) / len(claim_keywords) if claim_keywords else 0

        if match_ratio >= 0.7:  # Stricter threshold: 70% keyword match
            return {'match_type': 'supports', 'strength': match_ratio}
        elif match_ratio >= 0.4:  # 40% keyword match
            return {'match_type': 'weak_support', 'strength': match_ratio * 0.6}
        else:
            return {'match_type': 'neutral', 'strength': 0.0}

    async def run(self, claim: str, evidence: list[EvidenceItem]) -> dict:

        if not evidence:
            return {
                "label": VerdictLabel.UNVERIFIABLE.value,
                "confidence": 0.0,
                "explanation": "No evidence found for verification"
            }

        # Extract key components from claim
        claim_components = self._extract_key_components(claim)

        if not claim_components['all_keywords']:
            return {
                "label": VerdictLabel.UNVERIFIABLE.value,
                "confidence": 0.0,
                "explanation": "Claim contains no verifiable keywords"
            }

        # Analyze each evidence item
        supporting_evidence = 0
        contradicting_evidence = 0
        weak_evidence = 0
        total_strength = 0.0

        for i, item in enumerate(evidence):
            title_text = item.title
            snippet_text = item.snippet
            combined_text = f"{title_text} {snippet_text}"

            semantic_match = self._check_semantic_match(claim_components, combined_text)

            if semantic_match['match_type'] == 'supports':
                supporting_evidence += 1
                total_strength += semantic_match['strength']
            elif semantic_match['match_type'] == 'contradicts':
                contradicting_evidence += 1
                total_strength -= semantic_match['strength']  # Negative contribution
            elif semantic_match['match_type'] == 'weak_support':
                weak_evidence += 1
                total_strength += semantic_match['strength'] * 0.5  # Reduced contribution

        total_results = len(evidence)
        print(f"DEBUG: Supporting: {supporting_evidence}, Contradicting: {contradicting_evidence}, Weak: {weak_evidence}")

        # Decision rules with semantic validation
        if contradicting_evidence > 0:
            # Any contradiction makes it false
            label = VerdictLabel.FALSE.value
            confidence = min(0.9, contradicting_evidence / total_results)
            explanation = f"Evidence contradicts claim ({contradicting_evidence}/{total_results} sources)"
        elif supporting_evidence >= 2:
            # Strong support from multiple sources
            label = VerdictLabel.TRUE.value
            confidence = min(0.95, supporting_evidence / total_results)
            explanation = f"Strong supporting evidence from {supporting_evidence}/{total_results} sources"
        elif supporting_evidence >= 1 and weak_evidence >= 1:
            # Some strong + weak support
            label = VerdictLabel.TRUE.value
            confidence = min(0.8, (supporting_evidence + weak_evidence * 0.5) / total_results)
            explanation = f"Mixed supporting evidence ({supporting_evidence + weak_evidence}/{total_results} sources)"
        elif supporting_evidence == 1:
            # Only one strong source
            label = VerdictLabel.PARTIALLY_TRUE.value
            confidence = 0.6
            explanation = f"Limited supporting evidence (1/{total_results} sources)"
        elif weak_evidence >= 2:
            # Multiple weak sources
            label = VerdictLabel.PARTIALLY_TRUE.value
            confidence = min(0.5, weak_evidence / total_results * 0.5)
            explanation = f"Weak supporting evidence ({weak_evidence}/{total_results} sources)"
        elif total_results > 0:
            # No meaningful matches
            label = VerdictLabel.FALSE.value
            confidence = 0.0
            explanation = f"No supporting evidence found in {total_results} sources"
        else:
            label = VerdictLabel.UNVERIFIABLE.value
            confidence = 0.0
            explanation = "No results to verify against"

        return {
            "label": label,
            "confidence": round(confidence, 2),
            "explanation": explanation
        }
