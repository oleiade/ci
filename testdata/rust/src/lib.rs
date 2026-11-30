/// Returns a greeting.
pub fn hello() -> &'static str {
    "hello"
}

#[cfg(test)]
mod tests {
    use super::hello;

    #[test]
    fn returns_greeting() {
        assert_eq!(hello(), "hello");
    }
}
