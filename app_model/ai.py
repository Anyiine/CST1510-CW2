from openai import OpenAI, OpenAIError

# This sets the AI provider and model.
AI_PROVIDER = "groq"

AI_SETTINGS = {
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "llama-3.3-70b-versatile"
    },
    "openai": {
        "base_url": None,
        "model": "gpt-4o-mini"
    }
}

# This tells the AI how to answer questions.
SYSTEM_PROMPT = (
    "You are a careful data assistant. "
    "Answer using only the data summary. "
    "If the answer is not available, say so. "
    "Keep answers short."
)


# This creates a summary of the dataset.
def build_data_summary(df, sample_rows=5):
    lines = [
        f"The dataset has {len(df)} rows and these columns: {', '.join(df.columns)}."
    ]

    numbers = df.select_dtypes("number").drop(
        columns=["row_id"], errors="ignore"
    )

    if not numbers.empty:
        lines.append("Numeric columns (count, mean, min, max):")
        lines.append(
            numbers.describe().loc[
                ["count", "mean", "min", "max"]
            ].round(2).to_string()
        )

    # This counts the values in each category.
    for column in df.select_dtypes(exclude="number").columns:
        if 1 < df[column].nunique() <= 20:
            counts = df[column].value_counts().head(10)
            lines.append(
                f"Rows per {column}: " +
                ", ".join(f"{k}: {v}" for k, v in counts.items())
            )

    # This adds the first five rows.
    lines.append(f"First {sample_rows} rows:")
    lines.append(df.head(sample_rows).to_string(index=False))

    return "\n".join(lines)


# This connects the application to the AI service.
def make_client(api_key):
    settings = AI_SETTINGS[AI_PROVIDER]
    return OpenAI(
        api_key=api_key,
        base_url=settings["base_url"]
    )


# This sends questions and data to the AI.
def ask_ai(question, df, api_key=None, history=None, client=None):
    if client is None:
        if not api_key:
            return "No API key found."

        client = make_client(api_key)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)}
    ]

    # This includes previous messages.
    messages += history or []
    messages.append({"role": "user", "content": question})

    # This handles AI service errors.
    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2
        )

    except OpenAIError as error:
        return f"The AI service returned an error: {error}"

    return response.choices[0].message.content