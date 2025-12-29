import base64

with open("PA_BayesFilter.zip", "rb") as fin:
    encoded_string = base64.b64encode(fin.read()).decode("utf-8")

with open("PA_BayesFilter.b64", "w") as fout:
    fout.write(encoded_string)
