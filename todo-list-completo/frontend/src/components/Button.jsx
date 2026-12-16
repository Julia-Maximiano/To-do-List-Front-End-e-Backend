function Button({ children, type = 'button', disabled = false, variant = 'primary', onClick }) {
  return (
    <button
      type={type}
      disabled={disabled}
      onClick={onClick}
      className={`button button-${variant}`}
    >
      {children}
    </button>
  )
}

export { Button }
