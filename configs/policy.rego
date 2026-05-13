package aadevsecops

deny[msg] {
  some f
  f := input.files[_]
  endswith(f, ".pem")
  msg := sprintf("PEM private key file detected: %s", [f])
}
