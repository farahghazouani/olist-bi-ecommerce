# backend/app/agent/agent.py
import inspect
import ollama
from langdetect import detect, LangDetectException
from app.agent.tools import AVAILABLE_FUNCTIONS, TOOLS_SPEC

SYSTEM_PROMPT = """Tu es un assistant BI pour une plateforme e-commerce (marketplace Olist).

RÈGLES :
1. Pour une question portant sur des CHIFFRES ou des DONNÉES DE L'ENTREPRISE
   (ventes, CA, prévisions, performance, avis clients), tu DOIS utiliser le ou
   les outils appropriés — appelle TOUS les outils nécessaires, y compris
   plusieurs à la fois si la question en combine plusieurs (ex: "prévision ET
   classification" = 2 outils dans la même réponse).
2. Pour une salutation, une question sur toi-même, ou une conversation générale
   qui ne concerne PAS les données de l'entreprise, réponds normalement SANS
   utiliser d'outil.
3. N'ajoute JAMAIS de paramètre à un outil s'il n'est pas défini dans sa signature.
"""

TEMPLATES_FR = {
    "get_kpi_summary": lambda r: (
        f"Le chiffre d'affaires total est de {r['total_revenue']:,.2f} R$ "
        f"sur {r['total_orders']:,} commandes, avec un panier moyen de {r['avg_order_value']:.2f} R$."
    ),
    "get_revenue_by_month": lambda r: (
        f"Voici l'évolution du chiffre d'affaires sur {len(r)} mois "
        f"(du {r[0]['month']} au {r[-1]['month']})."
    )
    if isinstance(r, list) and len(r) > 0
    else "Aucune donnée d'évolution mensuelle disponible.",
    "get_revenue_last_week": lambda r: (
        f"Le chiffre d'affaires réalisé la semaine du {r['week']} est de "
        f"{r['revenue']:,.2f} R$ sur {r['n_orders']} commandes."
    ),
    "get_top_categories": lambda r: (
        "Voici le classement : "
        + "; ".join(
            f"{i+1}. {c['category']} ({c['revenue']:,.2f} R$)"
            for i, c in enumerate(r)
        )
    ),
    "forecast_next_week": lambda r: (
        f"La prévision de chiffre d'affaires pour la semaine prochaine "
        f"(après le {r['last_known_week']}) est de {r['predicted_next_week_revenue']:,.2f} R$."
    ),
    "classify_next_week": lambda r: (
        f"La performance commerciale prévue pour la semaine prochaine est "
        f"**{r['predicted_performance']}** (confiance : {r['confidence']*100:.1f}%)."
    ),
}

TEMPLATES_EN = {
    "get_kpi_summary": lambda r: (
        f"Total revenue is {r['total_revenue']:,.2f} R$ "
        f"across {r['total_orders']:,} orders, with an average order value of {r['avg_order_value']:.2f} R$."
    ),
    "get_revenue_by_month": lambda r: (
        f"Here is the revenue evolution over {len(r)} months "
        f"(from {r[0]['month']} to {r[-1]['month']})."
    )
    if isinstance(r, list) and len(r) > 0
    else "No monthly revenue data available.",
    "get_revenue_last_week": lambda r: (
        f"The realized revenue for the week of {r['week']} is "
        f"{r['revenue']:,.2f} R$ across {r['n_orders']} orders."
    ),
    "get_top_categories": lambda r: (
        "Top categories: "
        + "; ".join(
            f"{i+1}. {c['category']} ({c['revenue']:,.2f} R$)"
            for i, c in enumerate(r)
        )
    ),
    "forecast_next_week": lambda r: (
        f"The revenue forecast for next week (after {r['last_known_week']}) "
        f"is {r['predicted_next_week_revenue']:,.2f} R$."
    ),
    "classify_next_week": lambda r: (
        f"The predicted business performance for next week is "
        f"**{r['predicted_performance']}** (confidence: {r['confidence']*100:.1f}%)."
    ),
}


def detect_lang(text: str) -> str:
    """Détecte la langue de la question ('fr' par défaut si indétectable)."""
    try:
        code = detect(text)
        return "en" if code == "en" else "fr"
    except LangDetectException:
        return "fr"


def call_tool_safely(fn_name: str, fn_args: dict):
    fn = AVAILABLE_FUNCTIONS.get(fn_name)
    if fn is None:
        return {"error": f"Outil inconnu : {fn_name}"}
    valid_params = set(inspect.signature(fn).parameters.keys())
    filtered_args = {k: v for k, v in fn_args.items() if k in valid_params}
    try:
        return fn(**filtered_args)
    except Exception as e:
        return {"error": f"Erreur lors de l'exécution de {fn_name} : {str(e)}"}


def run_agent(
    user_message: str, model: str = "llama3.1:8b", max_iterations: int = 2
) -> str:
    lang = detect_lang(user_message)
    templates = TEMPLATES_EN if lang == "en" else TEMPLATES_FR

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    facts = []
    rag_context = ""
    need_rag_synthesis = False
    called_tools = set()

    for iteration in range(max_iterations):
        response = ollama.chat(
            model=model,
            messages=messages,
            tools=TOOLS_SPEC,
            options={"temperature": 0, "num_predict": 200},
            keep_alive="30m",  # Garde le modèle chargé en mémoire 30 minutes
        )
        tool_calls = response["message"].get("tool_calls")

        if not tool_calls:
            if iteration == 0:
                # Aucun outil nécessaire dès le départ -> conversation générale
                return response["message"]["content"]
            break  # plus rien à demander, on sort de la boucle agentique

        messages.append(response["message"])

        for tool_call in tool_calls:
            fn_name = tool_call["function"]["name"]
            fn_args = tool_call["function"]["arguments"]

            # Évite de rappeler un outil déjà exécuté dans une itération précédente
            call_signature = f"{fn_name}({fn_args})"
            if call_signature in called_tools:
                messages.append(
                    {"role": "tool", "content": "Déjà exécuté précédemment."}
                )
                continue
            called_tools.add(call_signature)

            result = call_tool_safely(fn_name, fn_args)
            print(f"🔧 [{lang}] {fn_name}({fn_args}) → {result}")

            messages.append({"role": "tool", "content": str(result)})

            if isinstance(result, dict) and "error" in result:
                facts.append(
                    f"Une erreur est survenue en récupérant cette information ({fn_name})."
                )
            elif fn_name == "search_reviews":
                need_rag_synthesis = True
                reviews = result.get("retrieved_reviews", [])
                if not reviews:
                    facts.append(
                        "Aucun avis client pertinent trouvé."
                        if lang == "fr"
                        else "No relevant customer reviews found."
                    )
                else:
                    rag_context += (
                        f"\nReviews found for '{fn_args.get('query', '')}':\n"
                    )
                    for i, rev in enumerate(reviews, 1):
                        rag_context += f'{i}. "{rev}"\n'
            elif fn_name in templates:
                try:
                    facts.append(templates[fn_name](result))
                except Exception as e:
                    print(
                        f"⚠️ Erreur de template pour {fn_name} : {e} | résultat brut : {result}"
                    )
                    facts.append(str(result))
            else:
                facts.append(str(result))

    if need_rag_synthesis and rag_context:
        lang_instruction = (
            "Answer STRICTLY in English. Do not use French."
            if lang == "en"
            else "Réponds STRICTEMENT en français. N'utilise pas l'anglais."
        )
        synthesis_prompt = (
            f'User question: "{user_message}"\n\n'
            f"Relevant customer reviews found (originally in Portuguese):\n{rag_context}\n\n"
            f"Instructions:\n"
            f"1. {lang_instruction}\n"
            f"2. Provide a clear, synthesized business answer — do not translate word-for-word,"
            f" summarize the key points raised by customers."
        )
        synthesis_response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": synthesis_prompt}],
            options={"temperature": 0},
            keep_alive="30m",  # Garde également le modèle en mémoire ici
        )
        facts.append(synthesis_response["message"]["content"])

    return (
        "\n\n".join(facts)
        if facts
        else (
            "I couldn't retrieve the requested information."
            if lang == "en"
            else "Je n'ai pas pu récupérer l'information demandée."
        )
    )